# Delhi High Court Case Status Fetcher

## Overview
A Playwright-powered Python+Flask web app to fetch Delhi High Court case status, parties, hearing dates, and order/judgment PDFs, bypassing CAPTCHA. Modern UI, robust error handling, and persistent logging.

## Features
- Search by Case Type, Number, and Year
- CAPTCHA bypass (auto-extracts code from page)
- Parses parties, dates, and PDF order/judgment links
- User-friendly UI and error messages
- Logs all queries and raw HTML in SQLite/PostgreSQL
- Download official court PDFs
- Contact/feature request page

## Setup
1. **Clone repo:**
   ```sh
   git clone <your-repo-url>
   cd court-data-fetcher
   ```
2. **Install dependencies:**
   ```sh
   pip install -r requirements.txt
   playwright install
   ```
3. **Set environment variables:**
   - `DATABASE_URL` (optional, defaults to SQLite)
   - `FLASK_ENV=production` (for prod)
4. **Run:**
   ```sh
   python src/app.py
   ```
5. **Open:**
   - [http://localhost:5000/](http://localhost:5000/)


## CAPTCHA Bypass Strategy (Detailed)
The Delhi High Court site uses a simple numeric CAPTCHA (3–6 digits) that is always visible on the page, either as plain text or inside a styled element (e.g., `<span>`, `<strong>`, `<b>`, or `<div>`). There is no image distortion or obfuscation.

**How the bypass works:**

1. **Page Load:** Playwright loads the search page and waits for the CAPTCHA input to appear.
2. **Element Scan:** The script queries all visible elements likely to contain the CAPTCHA (using selectors for `span`, `strong`, `b`, and `div`).
3. **Regex Extraction:** For each element, it checks if the text is all digits and 3–6 characters long. If not found, it falls back to searching the entire page text for a 3–6 digit number using regex (`\b\d{3,6}\b`).
4. **Auto-Fill:** Once found, the code is typed into the CAPTCHA input and also set in any hidden field (e.g., `randomid`).
5. **No Human/External Solver Needed:** This works because the CAPTCHA is not an image or complex challenge—just a visible number in the DOM.

**Code Example:**
```python
# Try to extract captcha from visible elements
for el in page.query_selector_all('span, strong, b, div'):
    text = el.inner_text().strip()
    if text.isdigit() and 3 <= len(text) <= 6:
        captcha_code = text
        break
# Fallback: extract from all text if not found
if not captcha_code:
    all_text = page.inner_text('body')
    match = re.search(r'\b\d{3,6}\b', all_text)
    if match:
        captcha_code = match.group(0)
```

This approach is robust, fast, and does not require any third-party CAPTCHA solving service.

## Sample `.env`
```
DATABASE_URL=sqlite:///court_data.db
FLASK_ENV=production
```

## License
MIT

## Demo Video
- See `demo.mp4` (screen-capture, ≤5 min, shows search, error handling, PDF download, and feature request form)

## Optional Extras
- Dockerfile included
- Pagination for multiple orders (if present)
- Simple unit tests (see `tests/`)
- GitHub Actions CI (see `.github/workflows/ci.yml`)
