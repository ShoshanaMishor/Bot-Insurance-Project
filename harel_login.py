# --- Helper Class Import ---
from harel_bot_helper import HarelBotHelper


import asyncio
from playwright.async_api import async_playwright
from logger import info, error
from datetime import datetime


CREDENTIALS_PATH = r'C:\Users\lab\Documents\projects\data.txt'


async def login():
    creds = HarelBotHelper.read_credentials(CREDENTIALS_PATH)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        try:
            await page.goto('https://www.harel-group.co.il', timeout=60000, wait_until='domcontentloaded')
            info('Navigated to Harel homepage')
            # 1. Click Personal Area
            try:
                personal_area_button = await HarelBotHelper.smart_find(page, 'button, a', 'אזור אישי', 'click')
                if personal_area_button and (await personal_area_button.count() > 0):
                    info('Waiting for new page after clicking Personal Area button')
                    async with browser.contexts[0].expect_page() as new_page_info:
                        await personal_area_button.first.click()
                    new_page = await new_page_info.value
                    page = new_page
                    info('Navigated to new Personal Area page')
                else:
                    time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
                    await page.screenshot(path=f'screenshots/personal_area_error_{time_suffix}.png')
                    error('Personal Area button not found')
                    return
            except Exception as e:
                error(f'Failed to click Personal Area: {e}')
                time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
                await page.screenshot(path=f'screenshots/personal_area_error_{time_suffix}.png')
                return
            # 2. Wait for page to load
            await HarelBotHelper.safe_wait(page, 5000, desc='personal area page load')
            # 3. Fill login details
            try:
                username_input = await HarelBotHelper.smart_find(page, 'input', 'מספר תעודת זהות', 'input')
                time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
                if not await HarelBotHelper.safe_fill(username_input, creds['username'], 'username', page, f'login_details_error_{time_suffix}.png'):
                    return
                phone_input = await HarelBotHelper.smart_find(page, 'input', 'טלפון', 'input')
                time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
                if not await HarelBotHelper.safe_fill(phone_input, creds['phone'], 'phone', page, f'login_details_error_{time_suffix}.png'):
                    return
            except Exception as e:
                error(f'Failed to fill login details: {e}')
                time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
                await page.screenshot(path=f'screenshots/login_details_error_{time_suffix}.png')
                return
            # 4. Select send code to email and click 'נשלח'
            try:
                email_option = await HarelBotHelper.smart_find(page, 'label, span, div', 'מייל', 'click')
                time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
                if not await HarelBotHelper.safe_click(email_option, 'send code to email', page, f'email_option_error_{time_suffix}.png'):
                    return
                send_button = await HarelBotHelper.smart_find(page, 'button, input[type="button"], div[role="button"]', 'נשלח', 'click')
                if send_button and (await send_button.count() > 0):
                    info("Clicking 'נשלח' button after choosing email option")
                    await send_button.first.click()
                    info("Clicked 'נשלח', now waiting for code input/modal...")
                    try:
                        # Wait for modal/code input field to appear (up to 60s)
                        code_input_selector = 'input[type="text"]'
                        await HarelBotHelper.wait_for_element(page, code_input_selector, "קוד", action_type='wait', timeout=60000)
                        info("Code input/modal detected after clicking 'נשלח'")
                    except Exception as modal_exc:
                        time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
                        await page.screenshot(path=f'screenshots/code_modal_error_{time_suffix}.png')
                        error(f"Code input/modal not detected after clicking 'נשלח': {modal_exc}")
                        return
                else:
                    time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
                    await page.screenshot(path=f'screenshots/email_option_error_{time_suffix}.png')
                    error("'נשלח' button not found after choosing email option")
                    return
            except Exception as e:
                error(f'Failed to select send code to email or click נשלח: {e}')
                time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
                await page.screenshot(path=f'screenshots/email_option_error_{time_suffix}.png')
                return
            # 5. Retrieve code from email
            code = HarelBotHelper.retrieve_code_from_email(
                creds.get('email_address', ''),
                creds.get('email_password', None),
                timeout=120
            )
            # 6. Enter code and log in
            try:
                code_input = await HarelBotHelper.smart_find(page, code_input_selector, 'קוד', 'input')
                time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
                if not await HarelBotHelper.safe_fill(code_input, code, 'code', page, f'code_submit_error_{time_suffix}.png'):
                    return
                submit_button = await HarelBotHelper.smart_find(page, 'button, input[type="submit"]', 'המשך', 'click')
                time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
                if not await HarelBotHelper.safe_click(submit_button, 'login/submit button', page, f'code_submit_error_{time_suffix}.png'):
                    return
            except Exception as e:
                error(f'Failed to enter code or submit: {e}')
                time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
                await page.screenshot(path=f'screenshots/code_submit_error_{time_suffix}.png')
                return
            # 7. Wait for dashboard and screenshot
            await HarelBotHelper.safe_wait(page, 8000, desc='dashboard load')
            time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
            await page.screenshot(path=f'screenshots/dashboard_{time_suffix}.png')
            info('Dashboard loaded and screenshot saved')
        except Exception as e:
            error(f'General login error: {e}')
            time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
            await page.screenshot(path=f'screenshots/general_error_{time_suffix}.png')
        return page

if __name__ == '__main__':
    asyncio.run(login())
