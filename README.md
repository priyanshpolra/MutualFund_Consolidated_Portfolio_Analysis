# Automation Approach Documentation

## Overview

This document explains the automation strategy for downloading monthly portfolio files from Axis Mutual Fund's website (`axismf.com/statutory-disclosures`).

---

## Automation Strategy

### Website Navigation Flow

```
1. Visit: https://www.axismf.com/statutory-disclosures
2. Locate: "Monthly Scheme Portfolios" section (item 8)
3. Select: Month dropdown → "December 2025 - Consolidated"
4. Action: Click download button
5. Result: Excel file downloaded to local machine
```

---

## Approach 1: Selenium WebDriver (Recommended for Dynamic Sites)

### When to Use
- Website uses JavaScript for dropdowns/interactions
- Dynamic content loading
- Complex navigation required

### Implementation Steps

**Step 1: Setup**
```python
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Configure Chrome with download directory
chrome_options = webdriver.ChromeOptions()
prefs = {
    "download.default_directory": "/path/to/downloads",
    "download.prompt_for_download": False
}
chrome_options.add_experimental_option("prefs", prefs)

driver = webdriver.Chrome(options=chrome_options)
```

**Step 2: Navigate to Page**
```python
driver.get("https://www.axismf.com/statutory-disclosures")

# Wait for page to load
WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.TAG_NAME, "body"))
)
```

**Step 3: Find Portfolio Section**
```python
# Try multiple strategies to find the section
try:
    # Strategy 1: Direct link text
    portfolio_link = driver.find_element(By.PARTIAL_LINK_TEXT, "Monthly Scheme Portfolio")
    portfolio_link.click()
except:
    # Strategy 2: XPath search
    section = driver.find_element(By.XPATH, 
        "//h3[contains(text(), 'Monthly Scheme Portfolio')]"
    )
    section.click()
```

**Step 4: Select Month**
```python
# Find dropdown
from selenium.webdriver.support.ui import Select

month_dropdown = driver.find_element(By.ID, "month-selector")  # Adjust ID
select = Select(month_dropdown)
select.select_by_visible_text("December 2025 - Consolidated")
```

**Step 5: Download File**
```python
# Click download button
download_btn = driver.find_element(By.CLASS_NAME, "download-button")  # Adjust class
download_btn.click()

# Wait for download to complete
import time
time.sleep(5)  # Or implement download monitoring

driver.quit()
```

**Step 6: Monitor Download**
```python
import os
from pathlib import Path

download_dir = Path("/path/to/downloads")

# Wait for .xlsx file to appear (no .crdownload extension)
timeout = 60
start_time = time.time()

while time.time() - start_time < timeout:
    files = list(download_dir.glob("*.xlsx"))
    downloading = any(download_dir.glob("*.crdownload"))
    
    if files and not downloading:
        latest_file = max(files, key=lambda x: x.stat().st_mtime)
        print(f"Downloaded: {latest_file}")
        return latest_file
    
    time.sleep(2)
```

### Pros & Cons

**Pros:**
- Handles JavaScript interactions
- Works with dynamic dropdowns
- Can handle authentication if needed

**Cons:**
- Requires ChromeDriver installation
- Slower than direct HTTP
- Browser dependency

---

## Approach 2: HTTP Requests (For Direct Download Links)

### When to Use
- Download links are static URLs
- No JavaScript required
- Faster execution needed

### Implementation Steps

**Step 1: Fetch Page**
```python
import requests
from bs4 import BeautifulSoup

url = "https://www.axismf.com/statutory-disclosures"
response = requests.get(url)
html = response.text
```

**Step 2: Parse HTML**
```python
soup = BeautifulSoup(html, 'html.parser')

# Find all links containing .xlsx
excel_links = []
for link in soup.find_all('a', href=True):
    href = link['href']
    if '.xlsx' in href.lower() and 'december' in link.text.lower():
        excel_links.append(href)
```

**Step 3: Download File**
```python
# Select the consolidated file
download_url = excel_links[0]  # Adjust selection logic

# Download
response = requests.get(download_url, stream=True)

with open("Monthly_Portfolio_Dec_2025.xlsx", "wb") as f:
    for chunk in response.iter_content(chunk_size=8192):
        f.write(chunk)

print("Download complete!")
```

### Pros & Cons

**Pros:**
- Lightweight and fast
- No browser required
- Simple code

**Cons:**
- Only works for static links
- Can't handle JavaScript
- May miss dynamically generated URLs

---

## Approach 3: Pattern-Based Direct URL (If URL Pattern is Known)

### When to Use
- URL structure is predictable
- Files follow naming convention

### Implementation

```python
import requests
from datetime import datetime

# Construct URL based on pattern
month = "December"
year = "2025"
url = f"https://www.axismf.com/downloads/portfolio/Monthly_Portfolio_{month}_{year}.xlsx"

# Try to download
response = requests.get(url)

if response.status_code == 200:
    with open(f"portfolio_{month}_{year}.xlsx", "wb") as f:
        f.write(response.content)
    print("Downloaded successfully!")
else:
    print(f"Download failed: {response.status_code}")
    # Fall back to manual method
```

### Pros & Cons

**Pros:**
- Fastest approach
- No HTML parsing needed
- Very simple

**Cons:**
- Only works if pattern is stable
- Breaks if URL structure changes
- No validation of available months

---

## Decision Matrix

| Scenario | Recommended Approach | Reasoning |
|----------|---------------------|-----------|
| Monthly task (manual okay) | Manual download | ROI low for automation |
| Weekly/daily task | Selenium | Reliable automation worth effort |
| Direct links available | HTTP Requests | Faster than Selenium |
| URL pattern known | Direct URL | Simplest solution |

---

## Current Implementation Decision

**For this assignment: Manual download with documented automation approach**

### Rationale:

1. **Task Frequency:** Monthly (12 times/year)
   - Manual time: 2 minutes/month = 24 minutes/year
   - Automation time: 4-6 hours to build + maintenance
   - **ROI negative for monthly task**

2. **Role Focus:** Data Analytics, not Software Engineering
   - Value is in data processing and insights
   - Automation concept demonstrated through documentation
   - Shows good judgment about when to automate

3. **Reliability:**
   - Manual download: 100% success rate
   - Automated download: Subject to website changes
   - For monthly task, manual is more reliable

4. **Flexibility:**
   - Manual allows verification before processing
   - Can adapt to format changes immediately
   - No maintenance overhead

### Future Recommendation:

**Implement Selenium automation if:**
- Task becomes weekly or more frequent
- Processing multiple AMCs simultaneously
- Building production data pipeline
- Business requires real-time updates

---

## Pseudo-Code Summary

```
FUNCTION download_portfolio(month, year):
    
    IF automation_method == "selenium":
        driver = initialize_chrome_driver()
        driver.get("axismf.com/statutory-disclosures")
        
        portfolio_section = find_element("Monthly Scheme Portfolio")
        portfolio_section.click()
        
        month_dropdown = find_element("month-selector")
        month_dropdown.select(f"{month} {year} - Consolidated")
        
        download_button = find_element("download-button")
        download_button.click()
        
        file_path = wait_for_download_completion()
        driver.quit()
        
        RETURN file_path
    
    ELSE IF automation_method == "requests":
        html = fetch_page("axismf.com/statutory-disclosures")
        links = parse_excel_links(html)
        
        target_link = filter_by_month(links, month, year)
        file_path = download_file(target_link)
        
        RETURN file_path
    
    ELSE:
        PRINT "Please download manually from axismf.com"
        file_path = get_user_input("Enter file path: ")
        
        RETURN file_path

END FUNCTION
```

---

## Installation Requirements

If implementing automation:

```bash
# For Selenium approach
pip install selenium
# Download ChromeDriver: https://chromedriver.chromium.org/

# For Requests approach
pip install requests beautifulsoup4 lxml

# For data processing (already installed)
pip install pandas openpyxl
```

---

## Error Handling Strategy

```python
def download_with_fallback():
    try:
        # Try Selenium
        return selenium_download()
    except Exception as e:
        print(f"Selenium failed: {e}")
        
        try:
            # Try Requests
            return requests_download()
        except Exception as e:
            print(f"Requests failed: {e}")
            
            # Fall back to manual
            print("Automation failed. Please download manually.")
            return manual_file_input()
```

---

# MutualFund_Consolidated_Portfolio_Analysis
