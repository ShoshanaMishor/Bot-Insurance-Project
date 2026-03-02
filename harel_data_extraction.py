from logger import info, error
from datetime import datetime
from typing import List

# This function assumes you have a Playwright page object after login
# and the dashboard is loaded.
async def extract_insurance_coverages(page) -> List[str]:
    """
    Locate the row where the first element contains 'Insurance Coverages' (כיסויים ביטוחיים),
    extract all other elements in that row, and return a list of insurance coverages.
    Saves a screenshot and logs any errors.
    """
    try:
        # Wait for the insurance coverages row to appear before extracting
        try:
            target_phrase = "כיסויים ביטוחיים"
            await page.wait_for_selector(f'xpath=//tr[td[contains(text(), "{target_phrase}")]]', timeout=30000)
            info("Insurance coverages row detected, starting extraction.")
        except Exception as e:
            error(f"Insurance coverages row did not load in time: {e}")
            time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
            await page.screenshot(path=f"screenshots/coverages_row_not_loaded_{time_suffix}.png")
            return []
        # Find the row containing the target phrase
        target_phrase = "כיסויים ביטוחיים"
        row = page.locator(f'xpath=//tr[td[contains(text(), "{target_phrase}")]]')
        count = await row.count()
        if not row or count == 0:
            error("Insurance Coverages row not found.")
            time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
            await page.screenshot(path=f"screenshots/coverage_not_found_{time_suffix}.png")
            return []
        # Extract all elements in the row except the first
        cells = await row.locator('td').all()
        if len(cells) < 2:
            error("No insurance coverage data found in row.")
            time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
            await page.screenshot(path=f"screenshots/coverage_row_empty_{time_suffix}.png")
            return []
        # Return the text of all cells except the first
        result = []
        for cell in cells[1:]:
            text = await cell.inner_text()
            result.append(text.strip())
        return result
    except Exception as e:
        error(f"Error extracting insurance coverages: {e}")
        time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
        await page.screenshot(path=f"screenshots/coverage_exception_{time_suffix}.png")
        return []
