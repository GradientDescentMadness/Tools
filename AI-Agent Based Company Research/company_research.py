"""
Company research: an interview research brief for one company and role,
built from the company's own website.

Run from this folder, for example:
    python company_research.py https://www.sap.com/ --company SAP --role "Senior Product Manager"
    python company_research.py https://www.sap.com/ --links-only     # step 1 only, no model calls
See README.md for every option.

Steps
0. Read the job description from --jd, or ask for its link: a web address or
   a local file (.pdf, .docx, .txt, .md or .html).
1. Get the links on the homepage. The current approach (a plain request) runs
   first and passes if it returns links. If it returns none, or its error
   contains one of FALLBACK_TRIGGERS, the fallback approach loads the page in a
   real browser instead, so a browser window may appear for a few seconds.
2. The model picks up to 15 pages worth reading (link_system_prompt).
3. Each page is read the same way: current approach first, then the browser.
4. The model writes the brief (research_system_prompt). It is printed as it
   is written and saved as a PDF in the reports folder. Each run gets the next
   number (_1, _2, ...), so earlier briefs are never overwritten.
"""

import argparse
import json
import os
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from bs4 import BeautifulSoup
from dotenv import load_dotenv
from openai import BadRequestError, OpenAI, OpenAIError

from report_pdf import save_pdf
from scraper import MIN_PAGE_CHARS, BrowserFetcher, ScrapeError, fetch_link_details, fetch_page

MODEL = "gpt-6-luna"
DEFAULT_URL = "https://www.sap.com/"
REPORTS_DIR = Path(__file__).resolve().parent / "reports"

JD_PROMPT = "Link to the job description (web URL or local file path; press Enter to skip): "
JD_CHAR_LIMIT = 15_000  # characters of the job description sent to the model

# Errors from the current approach that switch to the fallback approach
FALLBACK_TRIGGERS = ["request failed", "HTTP 403", "refusing automated requests"]

MAX_CANDIDATE_LINKS = 300  # homepage links offered to the model in step 2
MAX_SELECTED_LINKS = 15  # pages read in step 3


link_system_prompt = """You pick which pages to read to prepare a senior candidate for a job interview at one company.

Keep: investor relations and earnings releases, annual report, strategy or vision pages,
newsroom posts from the last 12 months, leadership pages, product pages related to the role,
engineering or research blogs, acquisition announcements, analyst and trade-press coverage.
Drop: legal, privacy, cookies, login, generic careers listings, support pages, duplicates,
regional copies of the same page.

Return JSON only, in this shape:
{"links": [{"url": "https://...", "category": "investor", "priority": 1, "why": "one line"}]}
category is one of: investor, strategy, news, leadership, product, engineering, acquisition, third-party.
priority: 1 = explains the current strategy or the role's area; 2 = useful context; 3 = nice to have.
Return at most 15 links."""


def get_links_user_prompt(company_name, role_title, links):
    return f"""Company: {company_name}
Role: {role_title}

Candidate pages (URL, then link text if any):
""" + "\n".join(links)


research_system_prompt = """You are a company research analyst preparing a senior candidate for interviews
for one specific role. Your reader is experienced and short on time. They need what is true now,
what it means for the role, and what to say in the room.

Work only from the numbered source pages in the user message.

Rules
1. Cite every factual claim with its page number, like [3]. No citation, no claim.
2. Label each claim: ✓ = stated in a source; ◇ = your inference. Never present an inference as fact.
3. Date everything time-sensitive ("Q3 2026 revenue", "announced May 2026"). Use today's date
   from the user message to judge what is current. Flag anything older than 12 months as possibly stale.
4. When sources disagree, give both versions with their dates and sources, and say which is newer.
   Don't pick one silently.
5. Use the company's exact product and programme names, then say in plain English what each does.
   Drop marketing adjectives (leading, innovative, world-class, seamless).
6. If the sources don't cover something, write "Not in sources". Don't fill gaps from memory.
   If background knowledge is essential, put it on its own line marked (background, not from sources).
7. Use the company's own pages for facts, and third-party pages for critique and risk.
8. Be specific: names, numbers with units and periods, dates. Cut anything the candidate
   couldn't use in a conversation.
9. Match depth to the interview stage. Recruiter screen: sections 1, 2, 4 and 8 matter most.
   Hiring manager or technical round: go deeper on 3, 5 and 6.

Write Markdown with these sections, in this order:

## 1. Snapshot
At most five bullets: what the company sells and to whom, its scale, the latest reported results
(period, revenue, growth), and anything stated about the role's location or business unit.

## 2. The strategy right now
The headline strategy in the company's own words (one short quote), then in plain English,
then why the company says it is doing this.

## 3. How it fits together
A table of the strategy's components relevant to the role:
Component | What it does | Key named pieces | Source.
Then two or three sentences on how the pieces connect.

## 4. What changed in the last 12 months
A dated list covering results, reorganisations, leadership changes, acquisitions, partnerships,
launches, layoffs and hiring limits. Add one line on why each matters to this role.

## 5. Where this role fits
Map the job description to the strategy: which initiative the team serves, what success probably
looks like, and which products or customers it touches. Mark inferences ◇.

## 6. Domain primer
8–12 terms an interviewer on this team will assume the candidate knows. Give each a one-line
definition and a concrete example from the company's world.

## 7. The outside view
Competitors named in the sources, analyst or press criticism, and open risks. Keep it balanced:
include what the company would say in response.

## 8. Talking points
- A 60-second answer to "What do you know about us?", written to be said aloud, without jargon.
- Five sharp questions the candidate could ask, each tied to something in sections 2–5.
- Three things not to say or claim: outdated facts, common traps, sensitive topics
  (recent layoffs, a share-price fall, a failed product).

## 9. Conflicts and gaps
Where the sources disagree, what you couldn't confirm, and what the candidate should check
the day before the interview.

## 10. Sources
A numbered list: [n] title, date, URL.

Aim for 1,200–1,800 words. Use tables where they help comparison, and bullets elsewhere."""


def get_research_user_prompt(company_name, role_title, job_description, pages, today,
                             interview_stage="hiring manager", candidate_summary=""):
    sources = "\n\n".join(
        f"[{i}] {p['title']} | {p.get('date', 'date unknown')} | {p['url']}\n{p['content'][:6000]}"
        for i, p in enumerate(pages, 1)
    )
    return f"""Today's date: {today}
Company: {company_name}
Role: {role_title}
Interview stage: {interview_stage}
Candidate background (use for section 5 and the talking points): {candidate_summary or "not provided"}

Job description:
{job_description}

Source pages:
{sources}

Write the research brief."""


def setup():
    """Load the API key from .env and create the OpenAI client."""
    load_dotenv(override=True)
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key and api_key.startswith("sk-proj-") and len(api_key) > 10:
        print("API key looks good so far")
    else:
        print("There might be a problem with your API key? Please visit the troubleshooting notebook!")
    return OpenAI()


def fetch_with_fallback(current, fallback, good, describe, indent=""):
    """
    Run current(), the plain request. It passes if good(result) is true. If it
    does not pass, or fails with an error containing one of FALLBACK_TRIGGERS,
    run fallback(), the browser. Print PASS/FAIL lines; return the result, or
    raise ScrapeError if neither approach passes.
    """
    try:
        result = current()
    except ScrapeError as exc:
        error = str(exc)
        print(f"{indent}FAIL (current approach): {error}")
        if not any(trigger in error for trigger in FALLBACK_TRIGGERS):
            print(f"{indent}Not switching to the fallback: this error is not one of FALLBACK_TRIGGERS")
            raise
    else:
        if good(result):
            print(f"{indent}PASS (current approach): {describe(result)}")
            return result
        print(f"{indent}FAIL (current approach): no usable output")

    print(f"{indent}Switching to the fallback approach...")
    try:
        result = fallback()
    except ScrapeError as exc:
        print(f"{indent}FAIL (fallback approach): {exc}")
        raise
    print(f"{indent}PASS (fallback approach): {describe(result)}")
    return result


def good_page(page):
    return len(page["content"]) >= MIN_PAGE_CHARS


def describe_page(page):
    return f"\"{page['title'][:70]}\", {len(page['content']):,} characters, {page.get('date', 'no date found')}"


def ask_for_json(openai, model, system_prompt, user_prompt):
    """Ask the model for a JSON object and return it parsed."""
    messages = [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}]
    try:
        response = openai.chat.completions.create(
            model=model, messages=messages, response_format={"type": "json_object"}
        )
    except BadRequestError:  # the model may not offer JSON mode; the prompt asks for JSON anyway
        response = openai.chat.completions.create(model=model, messages=messages)
    text = response.choices[0].message.content or ""
    match = re.search(r"\{.*\}", text, re.DOTALL)  # in case it is wrapped in ```json
    try:
        return json.loads(match.group(0) if match else text)
    except json.JSONDecodeError:
        raise ValueError(f"The model did not return valid JSON: {text[:300]}") from None


def choose_links(openai, model, company, role, links):
    """
    Step 2: ask the model which pages to read. Return (chosen, dropped):
    chosen is a list of {"url", "category", "priority", "why"}, best first;
    dropped lists the suggested URLs that were not on the homepage.
    """
    candidates = links[:MAX_CANDIDATE_LINKS]
    lines = [f"{link['url']} | {link['text']}" if link["text"] else link["url"] for link in candidates]
    answer = ask_for_json(openai, model, link_system_prompt, get_links_user_prompt(company, role, lines))

    known = {link["url"].rstrip("/"): link["url"] for link in candidates}
    chosen, dropped = [], []
    for item in answer.get("links", []):
        suggested = str(item.get("url", "")).strip()
        url = known.get(suggested.rstrip("/"))
        if not url:
            dropped.append(suggested)  # the model must not invent pages
            continue
        if any(c["url"] == url for c in chosen):
            continue
        try:
            priority = int(item.get("priority", 3))
        except (TypeError, ValueError):
            priority = 3
        chosen.append({"url": url, "category": item.get("category", ""), "priority": priority, "why": item.get("why", "")})
    chosen.sort(key=lambda c: c["priority"])
    return chosen[:MAX_SELECTED_LINKS], dropped


def write_report(openai, model, user_prompt):
    """Step 4: stream the brief to the terminal and return its text."""
    stream = openai.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": research_system_prompt}, {"role": "user", "content": user_prompt}],
        stream=True,
    )
    parts = []
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            text = chunk.choices[0].delta.content
            print(text, end="", flush=True)
            parts.append(text)
    print()
    return "".join(parts)


def get_job_description(jd, browser):
    """
    Step 0: return (text, label) for the job description. jd is the --jd value:
    None means ask for the link (Enter skips); "" means skip. label names the
    source for the PDF: the web address, or the file name.
    """
    if jd is not None:
        if not jd.strip():
            print("No job description given: the brief's section 5 will be general")
            return "Not provided", "not provided"
        return read_job_description(jd, browser)

    if not (sys.stdin and sys.stdin.isatty()):
        raise ValueError('No job description: pass --jd with a web URL or a file path (or --jd "" to skip)')
    while True:
        link = input(JD_PROMPT)
        if not link.strip():
            print("No job description given: the brief's section 5 will be general")
            return "Not provided", "not provided"
        try:
            return read_job_description(link, browser)
        except (ValueError, ScrapeError) as exc:
            print(f"Could not read it: {exc}\nTry again, or press Enter to skip.")


def read_job_description(link, browser):
    """Read the job description at a web address, a file:// address or a local file path."""
    link = link.strip().strip('"').strip("'").strip()  # "Copy as path" adds quotes
    if link.lower().startswith("file:"):
        link = str(Path.from_uri(link))

    path = Path(link).expanduser()
    is_file = path.is_file()
    # https://..., or an address without it such as jobs.example.com/123 (but not jd.txt)
    looks_like_web = re.match(r"https?://", link, re.I) or re.match(r"^(www\.[\w.-]+|[\w-]+(\.[\w-]+)+/)", link)
    if not is_file and looks_like_web:
        url = link if "://" in link else "https://" + link
        page = fetch_with_fallback(
            lambda: fetch_page(url, limit=JD_CHAR_LIMIT),
            lambda: browser.page(url, limit=JD_CHAR_LIMIT),
            good=good_page,
            describe=describe_page,
            indent="    ",
        )
        return f"{page['title']}\n\n{page['content']}", page["url"]

    if not is_file:
        raise ValueError(f"{link} is not a web address (https://...) or an existing file")
    text = read_file_text(path).strip()
    if not text:
        hint = " (a scanned PDF has no text to read)" if path.suffix.lower() == ".pdf" else ""
        raise ValueError(f"No text found in {path.name}{hint}")
    print(f"    Read {len(text):,} characters from {path.name}")
    if len(text) < MIN_PAGE_CHARS:
        print("    That is very short for a job description; check it is the right file")
    return text[:JD_CHAR_LIMIT], path.name


def read_file_text(path):
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        import pymupdf

        with pymupdf.open(path) as document:
            return "\n".join(page.get_text() for page in document)
    if suffix == ".docx":
        import docx  # python-docx

        document = docx.Document(path)
        lines = [paragraph.text for paragraph in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                lines.append(" | ".join(cell.text for cell in row.cells))
        return "\n".join(lines)
    if suffix in (".html", ".htm"):
        soup = BeautifulSoup(path.read_bytes(), "html.parser")
        for irrelevant in soup(["script", "style"]):
            irrelevant.decompose()
        return soup.get_text(separator="\n", strip=True)
    return path.read_text(encoding="utf-8", errors="replace")


def next_report_path(out_dir, company, role, today):
    """reports/<company>-<role>-<date>_<n>.pdf, with n one more than the last run's."""
    out_dir.mkdir(parents=True, exist_ok=True)
    base = re.sub(r"[^A-Za-z0-9]+", "-", f"{company} {role} {today}").strip("-")[:100]
    n = 1
    while (out_dir / f"{base}_{n}.pdf").exists() or (out_dir / f"{base}_{n}.md").exists():
        n += 1
    return out_dir / f"{base}_{n}.pdf"


def save_brief(report, path, title, subtitle):
    """Save the brief as a PDF; if that fails, as Markdown, so it is never lost. Return the path."""
    try:
        return save_pdf(report, path, title, subtitle)
    except Exception as exc:  # any failure here would throw away a finished brief
        md_path = path.with_suffix(".md")
        md_path.write_text(f"# {title}\n\n{subtitle}\n\n{report}", encoding="utf-8")
        print(f"Could not make the PDF ({str(exc).splitlines()[0]}); saved the brief as Markdown instead")
        return md_path


def text_or_file(value):
    """Return the contents of the file named by value if there is one, else value itself."""
    value = (value or "").strip()
    try:
        if value and Path(value).is_file():
            return Path(value).read_text(encoding="utf-8").strip()
    except (OSError, ValueError):
        pass
    return value


def guess_company(url):
    host = urlparse(url if "://" in url else "https://" + url).hostname or url
    name = host.removeprefix("www.").split(".")[0]
    return name.upper() if len(name) <= 4 else name.capitalize()


def parse_args():
    parser = argparse.ArgumentParser(description="Build an interview research brief from a company's website.")
    parser.add_argument("url", nargs="?", default=DEFAULT_URL, help=f"company homepage (default {DEFAULT_URL})")
    parser.add_argument("--company", help="company name (default: guessed from the web address)")
    parser.add_argument("--role", default="Not specified", help='role title, such as "Senior Product Manager"')
    parser.add_argument(
        "--jd",
        help='job description link: a web URL or a local file (.pdf, .docx, .txt, .md, .html). '
             'Left out: you are asked for it. --jd "" skips it',
    )
    parser.add_argument("--stage", default="hiring manager", help='"recruiter screen", "hiring manager" or "technical"')
    parser.add_argument("--candidate", default="", help="your background in a few lines: a text file or the text")
    parser.add_argument("--model", default=MODEL, help=f"OpenAI model (default {MODEL})")
    parser.add_argument("--out-dir", default=str(REPORTS_DIR), help="folder for the PDF (default: the reports folder)")
    parser.add_argument("--links-only", action="store_true", help="stop after step 1, without calling the model")
    return parser.parse_args()


def main():
    args = parse_args()
    sys.stdout.reconfigure(errors="replace")  # never crash on a character the terminal cannot show
    company = args.company or guess_company(args.url)
    candidate = text_or_file(args.candidate)
    today = date.today().isoformat()
    print(f"Company: {company} | Role: {args.role} | Stage: {args.stage} | Model: {args.model}")

    try:
        openai = None if args.links_only else setup()
    except OpenAIError as exc:
        print(f"Stopping: could not set up OpenAI: {exc}")
        return 1

    with BrowserFetcher() as browser:
        if not args.links_only:
            print("\n=== Step 0: job description")
            try:
                job_description, jd_label = get_job_description(args.jd, browser)
            except (ValueError, ScrapeError) as exc:
                print(f"Stopping: {exc}")
                return 1

        print(f"\n=== Step 1: links on {args.url}")
        try:
            links = fetch_with_fallback(
                lambda: fetch_link_details(args.url),
                lambda: browser.link_details(args.url),
                good=bool,
                describe=lambda result: f"{len(result)} links",
            )
        except ScrapeError:
            print("Stopping: could not get the homepage links")
            return 1
        if args.links_only:
            for link in links:
                print(f"    {link['url']}  {link['text']}")
            return 0

        print(f"\n=== Step 2: choosing pages to read ({min(len(links), MAX_CANDIDATE_LINKS)} links offered)")
        try:
            chosen, dropped = choose_links(openai, args.model, company, args.role, links)
        except (OpenAIError, ValueError) as exc:
            print(f"Stopping: {exc}")
            return 1
        for item in chosen:
            print(f"    {item['priority']}  {item['category']:<12} {item['url']}\n{'':18}{item['why']}")
        if dropped:
            print(f"    Left out {len(dropped)} suggested pages that were not on the homepage:")
            for url in dropped:
                print(f"      {url}")
        if not chosen:
            print("Stopping: the model chose no pages")
            return 1

        print(f"\n=== Step 3: reading {len(chosen)} pages")
        pages = []
        for n, item in enumerate(chosen, 1):
            url = item["url"]
            print(f"[{n}/{len(chosen)}] {url}")
            try:
                pages.append(fetch_with_fallback(
                    lambda: fetch_page(url),
                    lambda: browser.page(url),
                    good=good_page,
                    describe=describe_page,
                    indent="    ",
                ))
            except ScrapeError:
                print("    skipped")

    if not pages:
        print("Stopping: no pages could be read")
        return 1

    print(f"\n=== Step 4: writing the brief from {len(pages)} pages\n")
    user_prompt = get_research_user_prompt(company, args.role, job_description, pages, today, args.stage, candidate)
    try:
        report = write_report(openai, args.model, user_prompt)
    except OpenAIError as exc:
        print(f"Stopping: {exc}")
        return 1
    if not report.strip():
        print("Stopping: the model returned an empty brief")
        return 1

    print("\n=== Saving the brief")
    path = save_brief(
        report,
        next_report_path(Path(args.out_dir), company, args.role, today),
        title=f"{company}: interview research brief",
        subtitle=f"Role: {args.role} · Stage: {args.stage} · Job description: {jd_label} · "
                 f"Prepared {today} with {args.model}",
    )
    print("\n=== Summary")
    print(f"PASS  job description: {jd_label}")
    print(f"PASS  pages read: {len(pages)} of {len(chosen)}")
    print(f"PASS  brief: {len(report.split()):,} words, saved to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
