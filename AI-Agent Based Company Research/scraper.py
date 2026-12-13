"""
Fetch web pages for company research, in two ways:
- a plain request (fetch_website_contents, fetch_website_links,
  fetch_link_details, fetch_page): fast, but some sites refuse it;
- a real browser through Playwright (BrowserFetcher): slower, but it runs the
  page's JavaScript and more sites accept it.
"""

import re
import warnings
from urllib.parse import urldefrag, urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

try:
    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import sync_playwright
except ImportError:  # only BrowserFetcher needs Playwright
    sync_playwright = None

    class PlaywrightError(Exception):
        pass


# Standard headers to fetch a website
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
}

# Seconds to wait for (connecting, each read from the server)
TIMEOUT = (10, 20)

# Retry temporary failures only. Retry-After is ignored because a server can
# ask for a very long wait, which would look like a hung notebook cell.
RETRIES = Retry(
    total=2,
    backoff_factor=0.5,
    status_forcelist=(500, 502, 503, 504),
    respect_retry_after_header=False,
    raise_on_status=False,
)

STATUS_HINTS = {
    401: "the page needs a login",
    403: "the site is refusing automated requests",
    404: "the page does not exist, check the URL",
    429: "too many requests, wait a while before trying again",
}

PAGE_CHAR_LIMIT = 6_000  # characters of text kept per page by fetch_page and BrowserFetcher.page
MIN_PAGE_CHARS = 200  # a page with less text than this probably needs a browser

# Browsers tried by BrowserFetcher, in order. Headless opens no window but some
# sites refuse it; a normal browser window is accepted more often.
# No channel means the Chromium that comes with Playwright.
BROWSER_ATTEMPTS = [
    ("headless Chromium", {"headless": True}),
    ("Chrome window", {"headless": False, "channel": "chrome"}),
    ("Edge window", {"headless": False, "channel": "msedge"}),
    ("Chromium window", {"headless": False}),
]
BROWSER_TIMEOUT_MS = 30_000  # to load a page
BROWSER_SETTLE_MS = 5_000  # extra time for content added by JavaScript

# Where pages state their date, in order of preference: (attribute, value, label)
DATE_META = [
    ("property", "article:published_time", "published"),
    ("itemprop", "datePublished", "published"),
    ("name", "publish-date", "published"),
    ("name", "pubdate", "published"),
    ("name", "date", "dated"),
    ("name", "dc.date", "dated"),
    ("property", "article:modified_time", "updated"),
    ("itemprop", "dateModified", "updated"),
    ("property", "og:updated_time", "updated"),
]


class ScrapeError(RuntimeError):
    """The page could not be fetched, or it was not a web page."""


def _normalise_url(url):
    url = (url or "").strip()
    if not url:
        raise ScrapeError("No URL was given")
    if "://" not in url:
        url = "https://" + url
    return url


def _fetch(url):
    """
    Fetch the url with a plain request; return (parsed page, final url after redirects).
    Raise ScrapeError if there is no usable page, so that an error page
    is never mistaken for the website's real content.
    """
    url = _normalise_url(url)

    try:
        with requests.Session() as session:
            session.mount("https://", HTTPAdapter(max_retries=RETRIES))
            session.mount("http://", HTTPAdapter(max_retries=RETRIES))
            response = session.get(url, headers=headers, timeout=TIMEOUT)
    except requests.RequestException as exc:
        # After retries, the useful message is nested inside the exception
        reason = getattr(exc.args[0], "reason", None) if exc.args else None
        raise ScrapeError(f"Could not reach {url}: {reason or exc}") from None

    if not response.ok:
        hint = STATUS_HINTS.get(response.status_code, response.reason or "request failed")
        raise ScrapeError(f"{url} returned HTTP {response.status_code}: {hint}")

    content_type = response.headers.get("Content-Type", "")
    if content_type and "html" not in content_type.lower():
        raise ScrapeError(f"{url} is not a web page (Content-Type: {content_type})")

    return BeautifulSoup(response.content, "html.parser"), response.url


def _title(soup):
    return soup.title.get_text(strip=True) if soup.title else ""


def _visible_text(soup):
    """The page's text. Removes scripts and images from soup as it goes."""
    if not soup.body:
        return ""
    for irrelevant in soup.body(["script", "style", "img", "input"]):
        irrelevant.decompose()
    return soup.body.get_text(separator="\n", strip=True)


def fetch_website_contents(url):
    """
    Return the title and contents of the website at the given url;
    truncate to 2,000 characters as a sensible limit
    """
    soup, _ = _fetch(url)
    title = _title(soup)
    text = _visible_text(soup)
    if not text:
        warnings.warn(f"No text found at {url}; the page may be built with JavaScript", stacklevel=2)
    return ((title or "No title found") + "\n\n" + text)[:2_000]


def fetch_website_links(url):
    """
    Return the links on the website at the given url, as written in the page
    (so some may be relative, such as /about)
    """
    soup, _ = _fetch(url)
    links = [link.get("href") for link in soup.find_all("a")]
    links = [link for link in links if link]
    if not links:
        warnings.warn(f"No links found at {url}; the page may be built with JavaScript", stacklevel=2)
    return links


def fetch_link_details(url):
    """
    Return the links on the website at the given url as a list of
    {"url": full web address, "text": link text}, one entry per address.
    Links that are not web pages (mailto:, tel:, javascript:) are left out.
    """
    soup, final_url = _fetch(url)
    return _clean_links(
        (urljoin(final_url, a["href"]), a.get_text(" ", strip=True)) for a in soup.find_all("a", href=True)
    )


def fetch_page(url, limit=PAGE_CHAR_LIMIT):
    """
    Return the page at the given url as {"url", "title", "content", "date"},
    with content cut to limit characters. "date" is there only when the page
    states one, for example "published 2026-05-01".
    """
    soup, final_url = _fetch(url)
    date = page_date(soup)  # before _visible_text, which removes the scripts
    return _page_dict(final_url, _title(soup), date, _visible_text(soup), limit)


def _page_dict(url, title, date, text, limit):
    page = {"url": url, "title": title or "No title found", "content": text[:limit]}
    if date:
        page["date"] = date
    return page


def _clean_links(pairs):
    """Keep web links only, drop #fragments and duplicates, keep the first non-empty text."""
    links = {}
    for url, text in pairs:
        url = urldefrag((url or "").strip()).url
        if urlparse(url).scheme not in ("http", "https"):
            continue
        if not links.get(url):
            links[url] = " ".join((text or "").split())[:120]
    return [{"url": url, "text": text} for url, text in links.items()]


def page_date(soup):
    """Return the date the page states, such as "published 2026-05-01", or None."""
    for attr, value, label in DATE_META:
        tag = soup.find("meta", attrs={attr: re.compile(rf"^{re.escape(value)}$", re.I)})
        day = _iso_day(tag.get("content") if tag else None)
        if day:
            return f"{label} {day}"
    for script in soup.find_all("script", type="application/ld+json"):
        for key, label in (("datePublished", "published"), ("dateModified", "updated")):
            match = re.search(rf'"{key}"\s*:\s*"([^"]+)"', script.get_text())
            day = _iso_day(match.group(1) if match else None)
            if day:
                return f"{label} {day}"
    return None


def _iso_day(text):
    match = re.match(r"\s*(\d{4}-\d{2}-\d{2})", text or "")
    return match.group(1) if match else None


def _first_line(exc):
    return (str(exc).splitlines() or [""])[0]


LINKS_JS = """elements => elements.map(e => [
    typeof e.href === 'string' ? e.href : e.getAttribute('href'),
    e.innerText || e.getAttribute('aria-label') || ''
])"""


class BrowserFetcher:
    """
    Load pages in a real browser with Playwright, reusing one browser for all
    of them. The first page decides which browser: each of BROWSER_ATTEMPTS is
    tried until one is not refused, so a browser window may appear. Nothing
    starts until the first page is asked for. Use it in a with block so the
    browser is closed:

        with BrowserFetcher() as browser:
            links = browser.link_details("https://www.sap.com/")
            page = browser.page(links[0]["url"])
    """

    def __init__(self):
        self._playwright = None
        self._browser = None
        self.browser_name = None  # the browser in use, once one has worked

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        self.close()

    def close(self):
        if self._browser:
            self._browser.close()
            self._browser = None
        if self._playwright:
            self._playwright.stop()
            self._playwright = None

    def link_details(self, url):
        """Like fetch_link_details, but in the browser."""

        def read(page):
            # Read links from the live page: on some sites (sap.com) parsing
            # page.content() with BeautifulSoup misses over half of them
            pairs = page.eval_on_selector_all("a[href]", LINKS_JS)
            return _clean_links((urljoin(page.url, href or ""), text) for href, text in pairs)

        return self._load(url, read, good=bool)

    def page(self, url, limit=PAGE_CHAR_LIMIT):
        """Like fetch_page, but in the browser."""

        def read(page):
            date = page_date(BeautifulSoup(page.content(), "html.parser"))
            lines = (line.strip() for line in page.inner_text("body").splitlines())
            text = "\n".join(line for line in lines if line)
            return _page_dict(page.url, page.title(), date, text, limit)

        return self._load(url, read, good=lambda result: len(result["content"]) >= MIN_PAGE_CHARS)

    def _load(self, url, read, good):
        url = _normalise_url(url)
        if self._browser:
            return self._visit(self._browser, self.browser_name, url, read, good)

        if sync_playwright is None:
            raise ScrapeError(
                "The browser approach needs Playwright: pip install playwright, then playwright install chromium"
            )
        if self._playwright is None:
            self._playwright = sync_playwright().start()

        failures = []
        for name, options in BROWSER_ATTEMPTS:
            print(f"    trying {name}...")
            try:
                browser = self._playwright.chromium.launch(**options)
            except PlaywrightError as exc:
                failures.append(f"{name}: could not start ({_first_line(exc)})")
                continue
            try:
                result = self._visit(browser, name, url, read, good)
            except ScrapeError as exc:
                failures.append(str(exc))
                browser.close()
                continue
            print(f"    {name} worked; it will be used for the other pages")
            self._browser, self.browser_name = browser, name
            return result

        raise ScrapeError(f"No browser could load {url}: " + "; ".join(failures))

    def _visit(self, browser, name, url, read, good):
        page = browser.new_page()
        page.set_default_timeout(BROWSER_TIMEOUT_MS)
        try:
            response = page.goto(url, wait_until="domcontentloaded")
            try:
                page.wait_for_load_state("networkidle", timeout=BROWSER_SETTLE_MS)
            except PlaywrightError:
                pass  # busy pages never go quiet; use what has loaded
            status = response.status if response else None
            if status and status >= 400:
                raise ScrapeError(f"{name}: HTTP {status} ({STATUS_HINTS.get(status, 'request failed')})")
            result = read(page)
            if not good(result):
                raise ScrapeError(f"{name}: page loaded but had no usable content (title: {page.title()!r})")
            return result
        except PlaywrightError as exc:
            raise ScrapeError(f"{name}: {_first_line(exc)}") from None
        finally:
            page.close()
