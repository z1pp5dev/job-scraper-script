# Remote Job Market Monitor

**Automated Business Intelligence Script — Week 12 Capstone**

A Python web scraper that collects current remote programming job listings from [RemoteOK](https://remoteok.com/remote-programming-jobs) and exports them to a CSV file for analysis.

Built by Zach Harris as the final capstone project for a structured Python backend development curriculum (Week 12: Final Capstone & Portfolio Launch).

## 🎥 Walkthrough

Watch the capstone walkthrough on Loom: [Week 12 Capstone, RemoteOK Job Scraper](https://www.loom.com/share/55852eae68444250831d6dd8e6765243) (4:32) — a live run collecting 50 records, the CSV output in Google Sheets, a walk through the code, and the placeholder-row problem that led to fetching RemoteOK's AJAX endpoint.

## What It Does

Running the script:

1. Fetches job listing data from RemoteOK
2. Parses the HTML with BeautifulSoup to extract structured fields from each job row
3. Collects 50 job records
4. Exports the results to `Job_Listings.csv` using pandas

Each record contains:

| Column | Description |
| --- | --- |
| `job_id` | RemoteOK's unique ID for the listing |
| `company` | Hiring company name |
| `title` | Job title |
| `listing_url` | Full link to the job posting |
| `posted_time` | When the job was posted (ISO 8601 timestamp) |

Sample output row:

```csv
job_id,company,title,listing_url,posted_time
1138861,Tailscale,"Director, Production Engineering",https://remoteok.com/remote-jobs/remote-director-production-engineering-tailscale-1138861,2026-12-11T01:20:20+00:00
```

## How It Works

The script (`job_scraper.py`) uses `requests` to fetch the page and `BeautifulSoup` to parse it, then selects each `tr.job` row and pulls fields from row attributes (`data-id`, `data-company`, `data-href`) and inner elements (the `<h2>` title and the `<time>` element's `datetime` attribute). Relative listing links are converted to absolute URLs before export.

### The placeholder problem (and what I learned)

My first version scraped the main jobs page — and collected 9 records that were all fallback values (`N/A` / `Unknown`). Inspecting the first row's attributes in Jupyter Notebook showed why:

```python
{'class': ['placeholder', 'job']}
```

The HTML that `requests` downloads contains only empty placeholder rows. The real job listings are loaded afterward by JavaScript, which calls a separate AJAX endpoint and swaps the placeholders for real rows in the browser. Since `requests` doesn't run JavaScript, my script only ever saw the skeleton.

The fix was to request the same endpoint the page's JavaScript calls:

```
https://remoteok.com/remote-programming-jobs?action=get_jobs&premium=0&regular=1
```

That response is a bare fragment of job rows with no `<table id="jobsboard">` wrapper, so the script falls back to searching the whole document when the table isn't found:

```python
jobs_listed = soup.find("table", id="jobsboard") or soup
```

With those two changes, the same parsing code went from 9 empty placeholder records to 50 real job listings. My original attribute guesses (`data-id`, `data-company`, `data-href`) were correct all along — the data just wasn't in the document I was fetching.

## Tech Stack

- **Python 3.12**
- **requests** — HTTP fetching
- **BeautifulSoup4** — HTML parsing
- **pandas** — DataFrame construction and CSV export

## Prerequisites & Installation

Clone the repository and create a virtual environment:

```bash
git clone https://github.com/z1pp5dev/job-scraper-script
cd job-scraper-script
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python job_scraper.py
```

Expected output:

```text
Total job rows found: 50
Job ID: 1138861
Company Tailscale
Job Link /remote-jobs/remote-director-production-engineering-tailscale-1138861
Collected 50 records
Saved 50 records to Job_Listings.csv
```

(The first job shown will vary as new listings are posted.) The results are saved to `Job_Listings.csv` in the project folder.

## Defensive Programming

The script is written to fail gracefully instead of crashing on unexpected data:

- The HTTP request uses a timeout, `raise_for_status()`, and a `try`/`except` block that exits cleanly with a clear message if the fetch fails.
- Attribute lookups use `.get()` with fallback values (`"N/A"`, `"Unknown"`) so a missing attribute doesn't stop the run.
- Inner elements (title, posted time) are checked for `None` before use.
- The table lookup falls back to the whole document when the expected wrapper element is absent.

This approach paid off during development: when the script was scraping placeholder rows, the fallbacks reported the missing data clearly instead of crashing, which is how the AJAX issue was found.

## Limitations

- The script relies on RemoteOK's AJAX endpoint (`action=get_jobs`), which is undocumented and could change or stop working without notice.
- Job tags/skills are not collected: the tags cell in the AJAX response is empty, so that data isn't available from this source.
- Results reflect a single snapshot of the 50 most recent listings at runtime; the script does not paginate or store historical data.

## 🚀 About Me

I'm an independent backend developer, looking to create and share helpful and meaningful projects and programs for all to use!

## Support

For support, email z1pp5.dev02@gmail.com
