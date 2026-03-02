# Project Title: Harel Insurance Bot

## Bot Objective

Create a bot that logs into the Harel website and checks for existing insurance policies.

## 3-Tier Element Search Strategy
1. **Standard Stable Selector**: Uses the most stable, unique attributes (such as IDs, data-testids, or ARIA roles) discovered during the initial DOM inspection phase.
2. **Fuzzy Match**: If the standard selector fails, the bot falls back to fuzzy matching logic implemented in `.github/skills/fuzzy_matcher.py` to locate elements based on approximate text or attribute similarity.
3. **AI Analysis**: As a final recovery step, the bot leverages AI-driven analysis using prompts from `.github/prompts/find_element_prompt.md` to intelligently identify elements when other methods fail.

**URL:** [https://www.harel-group.co.il](https://www.harel-group.co.il) 
---

## Phase 1: Login

**Data Source:** `C:\Users\lab\Documents\projects\data.txt` 

**Action:** The bot shall click on the **"Personal Area" (אזור אישי)**.


2. 
**Wait:** Wait for the page to load.




3. 
**Data Entry:** Fill in the login details using the data retrieved from the data file.



4. 
**Verification:** Select the option to send an **identification code to email**.
	- **Note:** The email option may not be a direct button or input. It could be a label, span, or div beside or above the actual clickable element. Use the same robust fuzzy/beside/label association logic as for the login fields to reliably identify and select the email option.


5. 
**Retrieval:** Read the identification code from the email address provided in the data file.


6. 
**Submission:** Enter the code and log in.


7. 
**Confirmation:** Wait for the dashboard to load and **save a screenshot**.



---

## Phase 2: Data Extraction

1. 
**Search:** Locate a row where the first element contains the phrase: **"Insurance Coverages" (כיסויים ביטוחיים)**.


2. 
**Extraction:** Extract all other elements in that row and return a list of insurance coverages.


* 
**Example:** For the image `assets/Insurance_coverage.png`, the bot should return a list with the value: **"Mortgage Insurance - 2 policies" (ביטוח משכנתא - 2 פוליסות)**.





---

## General Rules

* 
**Error Handling:** In the event of any failure or crash, the bot must **save a screenshot**.


* 
**Logging:** Every action performed by the bot must be recorded in the log file: `logs\bot.log`.




---

**AI Architecture:** The bot's intelligence, including prompts and self-healing skills, is organized within the `ai_logic\` directory.





