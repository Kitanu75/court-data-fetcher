

# Utility to fetch all case types from the site
from playwright.sync_api import sync_playwright, Browser, Page
from bs4 import BeautifulSoup
import time
import random
import re

# Persistent Playwright session globals
_playwright = None
_playwright_browser = None
_playwright_page = None

# Utility to fetch all case types from the site
def get_case_types():
    url = "https://delhihighcourt.nic.in/app/get-case-type-status"
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, timeout=30000)
        page.wait_for_selector('#case_type', timeout=10000)
        page.wait_for_function("document.querySelectorAll('#case_type option').length > 5", timeout=10000)
        options = page.query_selector_all('#case_type option')
        case_types = []
        for opt in options:
            value = opt.get_attribute('value')
            text = opt.inner_text().strip()
            if value:
                case_types.append({'value': value, 'text': text})
        browser.close()
        return case_types
# Persistent session search_case_playwright
def search_case_playwright(case_type, case_number, filing_year, captcha_required=True):
    # Debug logging disabled; only Flask logs will be used

    process_start = time.time()

    url = "https://delhihighcourt.nic.in/app/get-case-type-status"
    ajax_results = {}
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/115.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.1 Safari/605.1.15",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ]
    user_agent = random.choice(user_agents)
    viewport = {"width": random.randint(1200, 1600), "height": random.randint(700, 1000)}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(user_agent=user_agent, viewport=viewport)
        # Intercept the DataTables AJAX response
        def handle_response(response):
            if (
                "get-case-type-status" in response.url
                and response.request.method == "POST"
                and "getCaseStatusDataTable" in response.url
            ):
                try:
                    ajax_results["json"] = response.json()
                except Exception:
                    pass
        page.on("response", handle_response)
        def handle_request(request):
            pass  # Debug logging disabled
        page.on("request", handle_request)
        # Minimal mouse movement for anti-bot, no extra waits
        page.mouse.move(random.randint(100, 400), random.randint(100, 400))
        page.mouse.move(random.randint(400, 800), random.randint(200, 600))
        page.mouse.wheel(0, random.randint(100, 400))
       
        page.goto(url, timeout=30000)
        page.mouse.move(random.randint(100, 400), random.randint(100, 400))
        page.mouse.move(random.randint(400, 800), random.randint(200, 600))
        page.mouse.wheel(0, random.randint(100, 400))
        
        page.wait_for_selector('#case_type', timeout=10000)
        
        page.select_option('#case_type', case_type)
        
        page.wait_for_selector('#case_year', timeout=5000)
       
        page.select_option('#case_year', str(filing_year))
      
        page.click('#case_number')
        page.type('#case_number', str(case_number), delay=random.randint(5, 20))
        if captcha_required:
            page.wait_for_selector('#captchaInput', timeout=10000)
            captcha_code = ''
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
            if not captcha_code:
                raise Exception('Captcha code not found')
            page.click('#captchaInput')
            page.type('#captchaInput', captcha_code, delay=random.randint(5, 20))
            page.evaluate(f"document.getElementById('randomid').value = '{captcha_code}'")
        # ...existing code...
        submit_btn = page.query_selector('#search')
        if not submit_btn:
            raise Exception('Submit button not found')
        submit_btn.click()
        # ...existing code...
        # Wait longer for AJAX/network activity and table to load
        page.wait_for_timeout(4000)
        try:
            page.wait_for_selector('#caseTable', timeout=10000)
        except Exception:
            page.wait_for_timeout(2000)
            pass
        # ...existing code...
        try:
            table_html = page.inner_html('#caseTable')
        except Exception:
            pass
        # Try to extract results from AJAX JSON if available
        process_end = time.time()
        if 'json' in ajax_results and ajax_results['json']:
            data = ajax_results['json']
            if 'data' in data and data['data']:
                rows = data['data']
                html = '<table class="table"><thead><tr>'
                headers = [
                    'S.No.',
                    'Diary No. / Case No.[STATUS]',
                    'Petitioner Vs. Respondent',
                    'Listing Date / Court No.'
                ]
                for h in headers:
                    html += f'<th>{h}</th>'
                html += '</tr></thead><tbody>'
                for i, row in enumerate(rows, 1):
                    html += '<tr>'
                    html += f'<td>{i}</td>'
                    for col in ['case_no', 'petitioner_respondent', 'listing_date_court_no']:
                        html += f'<td>{row.get(col, "")}</td>'
                    html += '</tr>'
                html += '</tbody></table>'
                browser.close()
                return {'success': True, 'html': html}
            else:
                browser.close()
                return {'success': True, 'html': '<div>No result found</div>'}
        try:
            table_html = page.inner_html('#caseTable')
            if table_html and 'No result found' not in table_html:
                soup = BeautifulSoup(table_html, 'html.parser')
                for a in soup.find_all('a', href=True):
                    href = a['href']
                    if '.pdf' in href.lower():
                        a['target'] = '_blank'
                        a['download'] = ''
                        a.clear()
                        a.append(BeautifulSoup('<svg style="vertical-align:middle;margin-right:4px;" width="18" height="18" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M10 3v8m0 0l-4-4m4 4l4-4M4 17h12" stroke="#00509e" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>', 'html.parser'))
                        a.append('Download PDF')
                new_html = str(soup)
                browser.close()
                return {'success': True, 'html': f'<table>{new_html}</table>'}
            else:
                browser.close()
                return {'success': True, 'html': '<div>No result found</div>'}
        except Exception:
            browser.close()
            return {'success': True, 'html': '<div>No result found</div>'}
        debug('Clicking submit button')
        submit_btn = page.query_selector('#search')
        if not submit_btn:
            debug('Submit button not found!')
            raise Exception('Submit button not found')
        submit_btn.click()
        debug('Form submitted, waiting for results')
        # Wait longer for AJAX/network activity and table to load
        page.wait_for_timeout(4000)
        try:
            page.wait_for_selector('#caseTable', timeout=10000)
        except Exception:
            page.wait_for_timeout(2000)
        debug('Result table loaded or timeout')
        try:
                # No wait here
            debug(f"[TABLE HTML after submit]\n{table_html[:2000]}... [truncated]")
        except Exception as e:
            debug(f"[TABLE HTML] Error: {e}")
        # Try to extract results from AJAX JSON if available
        process_end = time.time()
        debug(f"Total time taken for search_case_playwright: {process_end - process_start:.2f} seconds")
        if 'json' in ajax_results and ajax_results['json']:
            debug('Parsing results from AJAX JSON')
            data = ajax_results['json']
            # Build HTML table from JSON data
            if 'data' in data and data['data']:
                rows = data['data']
                html = '<table class="table"><thead><tr>'
                headers = [
                    'S.No.',
                    'Diary No. / Case No.[STATUS]',
                    'Petitioner Vs. Respondent',
                    'Listing Date / Court No.'
                ]
                for h in headers:
                    html += f'<th>{h}</th>'
                html += '</tr></thead><tbody>'
                for i, row in enumerate(rows, 1):
                    html += '<tr>'
                    html += f'<td>{i}</td>'
                    for col in ['case_no', 'petitioner_respondent', 'listing_date_court_no']:
                        html += f'<td>{row.get(col, "")}</td>'
                    html += '</tr>'
                html += '</tbody></table>'
                browser.close()
                return {'success': True, 'html': html}
            else:
                debug('AJAX JSON present but no data rows')
                browser.close()
                return {'success': True, 'html': '<div>No result found</div>'}
        # Fallback: scrape the visible table from the page
        debug('Falling back to scraping visible table HTML')
        try:
            table_html = page.inner_html('#caseTable')
            if table_html and 'No result found' not in table_html:
                browser.close()
                return {'success': True, 'html': f'<table>{table_html}</table>'}
            else:
                debug('No result found in visible table')
                browser.close()
                return {'success': True, 'html': '<div>No result found</div>'}
        except Exception as e:
            debug(f'Error scraping visible table: {e}')
            browser.close()
            return {'success': True, 'html': '<div>No result found</div>'}
    # Only reload if not already on the page
    if not page.url.startswith(url):
        page.goto(url, timeout=30000)
    # Human-like behavior: random mouse movement and scrolling
    page.wait_for_timeout(random.randint(1000, 2500))
    page.mouse.move(random.randint(100, 400), random.randint(100, 400))
    page.wait_for_timeout(random.randint(500, 1200))
    page.mouse.move(random.randint(400, 800), random.randint(200, 600))
    page.wait_for_timeout(random.randint(500, 1200))
    page.mouse.wheel(0, random.randint(100, 400))
    debug('Page loaded and human-like mouse movement done')

    # Wait for the dropdown to be present
    debug('Waiting for #case_type selector')
    page.wait_for_selector('#case_type', timeout=10000)
    debug('Selecting case type')
    page.select_option('#case_type', case_type)
    page.wait_for_timeout(random.randint(500, 1200))

    debug('Waiting for #case_year selector')
    debug('Selecting case year')
    page.wait_for_timeout(random.randint(500, 1200))
    debug('Clicking and typing case number')
    page.click('#case_number')
    page.type('#case_number', str(case_number), delay=random.randint(120, 250))
    page.wait_for_timeout(random.randint(500, 1200))

    if captcha_required:
        debug('Waiting for captcha input')
        page.wait_for_selector('#captchaInput', timeout=10000)
    # ...existing code...

def get_case_types():
    url = "https://delhihighcourt.nic.in/app/get-case-type-status"
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, timeout=30000)
        # Wait for the dropdown to be present and have at least 5 options (not just the placeholder)
        page.wait_for_selector('#case_type', timeout=10000)
        page.wait_for_function("document.querySelectorAll('#case_type option').length > 5", timeout=10000)
        options = page.query_selector_all('#case_type option')
        case_types = []
        for opt in options:
            value = opt.get_attribute('value')
            text = opt.inner_text().strip()
            if value:
                case_types.append({'value': value, 'text': text})
        browser.close()
        return case_types
from playwright.sync_api import sync_playwright, Browser, Page
from bs4 import BeautifulSoup
import time
import random

# Example usage:
if __name__ == "__main__":
    # Use a valid case_type and year from the dropdown
    case_type = "VAT APPEAL"  # Use the value attribute from the dropdown
    case_number = "12"
    filing_year = "2023"  # Make sure this year exists in the dropdown
    result_html = search_case_playwright(case_type, case_number, filing_year)
    print(result_html)
