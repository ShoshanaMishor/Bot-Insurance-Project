import asyncio
import harel_login
import harel_data_extraction
from logger import info, error

async def main():
    try:
        # Run login and get page object
        page = await harel_login.login()
        if page is None:
            error("Login failed. Aborting data extraction.")
            return
        # Wait for dashboard to load (wait for a unique element)
        try:
            # Replace this selector with a reliable dashboard selector if known
            await page.wait_for_selector('text=הראל שלי', timeout=20000)
            info("Dashboard element detected, starting extraction.")
        except Exception as e:
            error(f"Dashboard did not load in time: {e}")
            return
        # Phase 2: Data Extraction
        coverages = await harel_data_extraction.extract_insurance_coverages(page)
        print("Extracted Insurance Coverages:", coverages)
        info(f"Extracted Insurance Coverages: {coverages}")
    except Exception as e:
        error(f"Main bot error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
