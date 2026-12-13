# AI-Agent Based Company Research

Builds an interview research brief for one company and one role, and saves it as a PDF.

It reads the company's homepage, asks an OpenAI model which pages are worth reading (investor relations, strategy, news, products), reads those pages, then has the model write a cited brief: strategy, recent changes, where the role fits, a domain primer, talking points and questions to ask.

## What you need

- Python 3.13 or later (tested with 3.15).
- The packages:
  ```
  pip install requests beautifulsoup4 python-dotenv openai playwright markdown-it-py pymupdf python-docx
  playwright install chromium
  ```
- A `.env` file in this folder with your OpenAI key:
  ```
  OPENAI_API_KEY=sk-proj-...
  ```
- Google Chrome or Microsoft Edge (optional). Some sites, such as sap.com, refuse scripts and are only read through a normal browser window. Without Chrome or Edge, Playwright's own Chromium is used.

## Files

| File | What it is |
|---|---|
| `company_research.py` | The program: run it from the command line or from the notebook |
| `scraper.py` | Fetches pages: a plain request first, a real browser if the site refuses it |
| `report_pdf.py` | Turns the brief into a PDF |
| `Company Research.ipynb` | Notebook: link experiments (cells 1–4) and a cell that runs the program |
| `reports/` | The PDFs |

## Command line

Run from this folder:

```
python company_research.py [URL] [--company NAME] [--role TITLE] [--jd LINK] [--stage STAGE]
                           [--candidate TEXT_OR_FILE] [--model MODEL] [--out-dir FOLDER] [--links-only]
```

| Option | Meaning | Default |
|---|---|---|
| `URL` | The company's homepage | `https://www.sap.com/` |
| `--company` | Company name, as it should appear in the brief | Guessed from the address (sap.com gives SAP) |
| `--role` | The role title | `Not specified` |
| `--jd` | Link to the job description: a web address or a local file. Left out, you are asked for it. `--jd ""` skips it | Asked for |
| `--stage` | `"recruiter screen"`, `"hiring manager"` or `"technical"`. Changes which sections get the most depth | `hiring manager` |
| `--candidate` | Your background in a few lines, or the path of a text file holding it. Used for "Where this role fits" and the talking points | None |
| `--model` | OpenAI model | `gpt-6-luna` |
| `--out-dir` | Folder for the PDF | `reports` |
| `--links-only` | Only list the homepage links. No model calls, no cost | Off |

Put quotes around any value with spaces. Examples:

```
# Asks for the job description link, then runs
python company_research.py https://www.sap.com/ --company SAP --role "Senior Product Manager, Business AI"

# Job description from a web page, with a different model (model names are lowercase)
python company_research.py https://www.sap.com/ --company SAP --role "Data Science Chief Expert - Finance" --model gpt-5.4-nano --jd "https://careers.sap.com/job/Bangalore-Data-Science-Chief-Expert-Finance-560066/1430740933/"

# Job description from a local file
python company_research.py https://www.sap.com/ --company SAP --role "Senior Product Manager" --jd "C:\Users\me\Downloads\SAP JD.pdf"

# Job description from a web page, recruiter screen, with your background from a file
python company_research.py https://www.jpmorgan.com/ --company "J.P. Morgan" --role "VP, Payments Product" --jd https://jobs.example.com/job/12345 --stage "recruiter screen" --candidate me.txt

# No job description
python company_research.py https://printo.in --company Printo --role "Product Manager" --jd ""

# Just check that the homepage can be read
python company_research.py https://www.sap.com/ --links-only
```

The program exits with code 0 when the PDF is saved, and 1 when it stops early. The last thing it prints says why.

## Notebook

Open `Company Research.ipynb` and go to **Interview research brief** at the end. You don't need to run cells 1–4 first.

1. Edit the settings cell and run it. It asks for the job description link in a box at the top of VS Code: paste a web address or a file path, or press Enter to skip.
   ```python
   COMPANY_URL = "https://www.sap.com/"
   COMPANY = "SAP"
   ROLE = "Senior Product Manager, Business AI"
   STAGE = "hiring manager"   # "recruiter screen", "hiring manager" or "technical"
   CANDIDATE = ""             # a few lines about you, or the path of a text file
   JD_LINK = input("Link to the job description ...")
   ```
2. Run the cell after it. It runs the program with those settings, and the progress and the brief appear below the cell:
   ```
   !"{sys.executable}" -u company_research.py "{COMPANY_URL}" --company "{COMPANY}" --role "{ROLE}" --stage "{STAGE}" --candidate "{CANDIDATE}" --jd "{JD_LINK}"
   ```
   To use any other option from the table above, add it to the end of that line, for example `--out-dir "D:\Interviews"`.

The program runs as a separate process because Playwright's browser can't run inside a notebook kernel. It uses the same Python as the notebook (`sys.executable`), so the packages must be installed for that Python.

## The job description

`--jd`, the prompt and `JD_LINK` all accept:

- A web address: `https://...`, or `www...` or `jobs.example.com/123` without the `https://`.
- A local file path, with or without quotes, so you can paste from **Copy as path**. A relative path starts from this folder.
- A `file:///C:/...` address.

File types: `.pdf`, `.docx`, `.txt`, `.md`, `.html`. A scanned PDF has no text to read, so you get an error. Job sites that need a login, such as LinkedIn, usually can't be read. Save the posting as a PDF or text file and give that instead. The first 15,000 characters are used.

## Output

The brief is saved as `reports/<Company>-<Role>-<date>_<n>.pdf`, for example `reports/SAP-Senior-Product-Manager-Business-AI-2026-12-12_1.pdf`. A second run for the same company, role and day saves `..._2.pdf`, and so on, so earlier briefs are never overwritten.

If the PDF can't be made, for example because Chromium isn't installed, the brief is saved as a `.md` file with the same name instead.

## How it works

0. **Job description:** read from `--jd`, or asked for.
1. **Homepage links:** a plain request runs first and passes if it returns links. If it returns nothing, or fails with an error containing `request failed`, `HTTP 403` or `refusing automated requests` (`FALLBACK_TRIGGERS` in `company_research.py`), the page is loaded in a real browser instead. The browsers are tried in this order: headless Chromium (no window), a Chrome window, an Edge window, a Chromium window. The first one that works is reused for every later page, so a window may stay open for a minute or two.
2. **Choose pages:** the model picks up to 15 links. Links it suggests that aren't on the homepage are printed and dropped.
3. **Read pages:** each page is fetched the same way as the homepage, and the first 6,000 characters of each are used.
4. **Write the brief:** the model writes it from those pages only, citing each fact as `[n]`. It marks facts stated in a source with ✓ and its own inferences with ◇.

Each run makes two model calls. A run takes a few minutes, mostly reading pages in the browser.

## Limits

- Sources come only from links on the homepage, so the brief has no outside coverage unless the homepage links to it. Many pages carry no date, and the brief marks those "date unknown".
- The brief is only as current as the company's own pages. Check anything important before the interview: section 9 lists what to check.

## Troubleshooting

| You see | What to do |
|---|---|
| `HTTP 403: the site is refusing automated requests` | Nothing: the program switches to the browser by itself. Let the browser window finish. |
| `Could not reach ...: actively refused it` or `Failed to resolve` | Check the address, for example `printo.in`, not `printo.com`. A browser won't help here, so there is no fallback. |
| `No job description: pass --jd ...` | The program can't ask when there is no terminal, such as from the notebook. Pass `--jd`, or `--jd ""` to skip. |
| `There might be a problem with your API key?` | Check `OPENAI_API_KEY` in `.env`. |
| `Could not make the PDF` | Run `playwright install chromium`. The brief was saved as `.md`. |
| VS Code: `Import "openai" could not be resolved` | VS Code is using a different Python. Choose **Python: Select Interpreter** and pick the Python that has the packages. |
| Notebook cells 1–4 don't pick up a change to `scraper.py` | Restart the kernel. |
