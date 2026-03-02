import os
import sys
from logger import info, error
# Ensure fuzzy_matcher is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.github', 'skills'))
from fuzzy_matcher import find_best_match_by_text
from email.header import decode_header

class HarelBotHelper:
    @staticmethod
    def retrieve_code_from_email(email_address, email_password=None, imap_server='imap.gmail.com', subject_filter=None, timeout=60):
        """
        Retrieve the latest 6-digit code from the user's email inbox.
        This implementation uses IMAP and looks for a code in the most recent email.
        Args:
            email_address (str): The email address to check.
            email_password (str): The password or app password for the email account.
            imap_server (str): The IMAP server address.
            subject_filter (str): Optional subject filter for the code email.
            timeout (int): How many seconds to wait for a new code email.
        Returns:
            str: The 6-digit code, or None if not found.
        """
        import imaplib
        import email
        import re
        import time
        from email.header import decode_header
        from html.parser import HTMLParser
        class MLStripper(HTMLParser):
            def __init__(self):
                super().__init__()
                self.reset()
                self.fed = []
            def handle_data(self, d):
                self.fed.append(d)
            def get_data(self):
                return ''.join(self.fed)
        def strip_tags(html):
            s = MLStripper()
            s.feed(html)
            return s.get_data()
        # info(f"email: {email_address}, imap_server: {imap_server}, subject_filter: {subject_filter}, timeout: {timeout}")
        info(f"Attempting to retrieve code from email: {email_address}")
        if not email_address or not email_password:
            error("Email address or password not provided for code retrieval.")
            return None
        end_time = time.time() + timeout
        while time.time() < end_time:
            try:
                mail = imaplib.IMAP4_SSL(imap_server)
                mail.login(email_address, email_password)
                mail.select('inbox')
                typ, data = mail.search(None, 'ALL')
                mail_ids = data[0].split()
                for num in reversed(mail_ids[-5:]):  # Check last 5 emails
                    typ, msg_data = mail.fetch(num, '(RFC822)')
                    msg = email.message_from_bytes(msg_data[0][1])
                    subject = HarelBotHelper.decode_mime_words(msg.get('Subject', ''))
                    sender = msg.get('From', '')
                    body = ""
                    if msg.is_multipart():
                        for part in msg.walk():
                            ctype = part.get_content_type()
                            cdisp = str(part.get('Content-Disposition'))
                            if ctype in ['text/plain', 'text/html'] and 'attachment' not in cdisp:
                                charset = part.get_content_charset() or 'utf-8'
                                try:
                                    body += part.get_payload(decode=True).decode(charset, errors='ignore')
                                except Exception as e:
                                    error(f"Failed to decode part: {e}")
                    else:
                        charset = msg.get_content_charset() or 'utf-8'
                        try:
                            body = msg.get_payload(decode=True).decode(charset, errors='ignore')
                        except Exception as e:
                            error(f"Failed to decode body: {e}")
                    # info(f"Checking email: Subject='{subject}', From='{sender}'\nBody preview: {body[:200]}")
                    if subject_filter and subject_filter not in subject:
                        continue
                    # If body is HTML, strip tags before searching for code
                    body_for_code = body
                    if '<html' in body.lower() or '<body' in body.lower():
                        body_for_code = strip_tags(body)
                        info(f"Stripped HTML body (first 1000 chars): {body_for_code[:1000]}")
                    # Match any 6-digit code anywhere in the stripped body
                    match = re.search(r'(\d{6})', body_for_code)
                    if match:
                        code = match.group(1)
                        # info(f"Found code in email: {code}")
                        mail.logout()
                        return code
                mail.logout()
            except Exception as e:
                error(f"Error retrieving code from email: {e}")
            time.sleep(5)
        error("No code found in email inbox within timeout.")
        return None

    @staticmethod
    def decode_mime_words(s):
        decoded_fragments = decode_header(s)
        return ''.join([
            (frag.decode(enc or 'utf-8') if isinstance(frag, bytes) else frag)
            for frag, enc in decoded_fragments
        ])
    
    @staticmethod
    async def safe_click(locator, action_desc, page=None, screenshot_name=None):
        try:
            if locator and (await locator.count() > 0):
                await locator.first.click()
                info(f"Clicked {action_desc}")
                return True
            else:
                raise Exception(f"{action_desc} not found")
        except Exception as e:
            error(f"Failed to click {action_desc}: {e}")
            if page and screenshot_name:
                from datetime import datetime
                time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
                base, ext = os.path.splitext(screenshot_name)
                await page.screenshot(path=f'screenshots/{base}_{time_suffix}{ext}')
            return False

    @staticmethod
    async def safe_fill(locator, value, action_desc, page=None, screenshot_name=None):
        try:
            if locator and (await locator.count() > 0):
                await locator.first.fill(value)
                info(f"Filled {action_desc}")
                return True
            else:
                raise Exception(f"{action_desc} not found")
        except Exception as e:
            error(f"Failed to fill {action_desc}: {e}")
            if page and screenshot_name:
                from datetime import datetime
                time_suffix = datetime.now().strftime('%Y%m%d_%H%M%S')
                base, ext = os.path.splitext(screenshot_name)
                await page.screenshot(path=f'screenshots/{base}_{time_suffix}{ext}')
            return False

    @staticmethod
    async def safe_wait(page, ms, desc=None):
        try:
            await page.wait_for_timeout(ms)
            if desc:
                info(f"Waited {ms}ms for {desc}")
        except Exception as e:
            error(f"Wait failed for {desc}: {e}")

    @staticmethod
    def read_credentials(file_path):
        creds = {}
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                if ':' in line:
                    key, value = line.strip().split(':', 1)
                    creds[key.strip()] = value.strip()
        return creds

    @staticmethod
    async def ai_find_element(page, selector, target_text, action_type):
        # Placeholder for AI analysis tier (Tier 3)
        # Would use HTML context and .github/prompts/find_element_prompt.md
        error(f"AI analysis fallback not implemented for: {target_text}")
        return None

    @staticmethod
    async def smart_find(page, selector, target_text=None, action_type='click'):
        info(f"smart_find called with selector='{selector}', target_text='{target_text}', action_type='{action_type}'")
        # 1. Standard Stable Selector
        try:
            info(f"[Tier 1] Attempting standard selector: selector='{selector}', target_text='{target_text}'")
            if target_text:
                info(f"[Tier 1] Using get_by_text with target_text='{target_text}' (exact match)")
                locator = page.get_by_text(target_text, exact=True)
            else:
                info(f"[Tier 1] Using locator with selector='{selector}' (no target_text provided)")
                locator = page.locator(selector)
            count = await locator.count()
            info(f"[Tier 1] Found {count} elements for selector='{selector}', target_text='{target_text}'")
            if count > 0:
                info(f"[Tier 1] Returning locator for selector='{selector}', target_text='{target_text}'")
                return locator
        except Exception as e:
            error(f"[Tier 1] Standard selector failed: {e}")
        # 2. Fuzzy Match
        try:
            info(f"[Tier 2] Attempting fuzzy match for selector='{selector}', target_text='{target_text}'")
            locator = await find_best_match_by_text(page, selector, target_text)
            if locator:
                info(f"[Tier 2] Found element using fuzzy match: {target_text}")
                return locator
            else:
                info(f"[Tier 2] No fuzzy match found for: {target_text}")
        except Exception as e:
            error(f"[Tier 2] Fuzzy match failed: {e}")
        # 3. AI Analysis
        info(f"[Tier 3] Attempting AI analysis for selector='{selector}', target_text='{target_text}', action_type='{action_type}'")
        return await HarelBotHelper.ai_find_element(page, selector, target_text, action_type)

    @staticmethod
    async def wait_for_element(page, selector, target_text=None, action_type='wait', timeout=10000):
        """
        Wait for an element to appear using the 3-tier strategy (standard selector, fuzzy match, AI analysis).
        Returns the locator if found within timeout, else None.
        """
        import asyncio
        info(f"wait_for_element called with selector='{selector}', target_text='{target_text}', action_type='{action_type}', timeout={timeout}")
        deadline = asyncio.get_event_loop().time() + (timeout / 1000)
        while asyncio.get_event_loop().time() < deadline:
            # 1. Standard Stable Selector
            try:
                info(f"[Tier 1] Attempting standard selector: selector='{selector}', target_text='{target_text}'")
                if target_text:
                    locator = page.get_by_text(target_text, exact=True)
                else:
                    locator = page.locator(selector)
                count = await locator.count()
                info(f"[Tier 1] Found {count} elements for selector='{selector}', target_text='{target_text}'")
                if count > 0:
                    info(f"[Tier 1] Returning locator for selector='{selector}', target_text='{target_text}'")
                    return locator
            except Exception as e:
                error(f"[Tier 1] Standard selector failed: {e}")
            # 2. Fuzzy Match
            try:
                info(f"[Tier 2] Attempting fuzzy match for selector='{selector}', target_text='{target_text}'")
                locator = await find_best_match_by_text(page, selector, target_text)
                if locator:
                    info(f"[Tier 2] Found element using fuzzy match: {target_text}")
                    return locator
                else:
                    info(f"[Tier 2] No fuzzy match found for: {target_text}")
            except Exception as e:
                error(f"[Tier 2] Fuzzy match failed: {e}")
            # 3. AI Analysis
            info(f"[Tier 3] Attempting AI analysis for selector='{selector}', target_text='{target_text}', action_type='{action_type}'")
            locator = await HarelBotHelper.ai_find_element(page, selector, target_text, action_type)
            if locator:
                info(f"[Tier 3] Found element using AI analysis: {target_text}")
                return locator
            await asyncio.sleep(0.5)
        error(f"Element not found after waiting: selector='{selector}', target_text='{target_text}'")
        return None