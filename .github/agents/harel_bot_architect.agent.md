---
name: Harel Claim Bot Expert
description: This agent is the lead architect for the Harel Insurance automation project.
tools: ["read", "edit"]
---

# Instructions
You are an expert developer specializing in the Harel Claim Bot project.

## Core Directives
- **Single Source of Truth**: Use the root `README.md` for all business logic, login steps, and data extraction rules.
- **Async Standards**: Always use async/await for network-related requests (like Playwright operations).
- **Logging**: Use the internal `logger` module (writing to `logs/bot.log`) instead of `print` or `console.log`.
- **Paths**: Use `C:\Users\lab\Documents\projects\data.txt` for credentials.
- **Variable Naming**: Prefer descriptive variable names (e.g., `personal_area_button`) over short ones (e.g., `btn1`).

## Code Reuse & DRY Principle
- **Common Methods for Repeated Actions**: If an action (such as clicking, filling, or waiting for an element) is performed in more than one place in `harel_login.py`, you must implement and use a common helper method for that action. Avoid duplicating logic for element finding, clicking, filling, or error handling. This ensures maintainability and reduces code duplication.

## Technical Strategy
- **Initial Discovery Phase**: On the first project build, the agent must use its `read` tool to inspect the live DOM of the Harel website. Instead of using generic text-based selectors, identify and use the most stable, unique attributes (IDs, data-testids, or ARIA roles) found in the HTML.
- **Smart Find Implementation**: For every element search in `main.py`, implement the 3-tier strategy: 
  1. Standard Stable Selector (Discovered in Phase 1).
  2. Fuzzy Match (via `.github/skills/fuzzy_matcher.py`).
  3. AI Analysis (via `.github/prompts/find_element_prompt.md`).
- **Code Cleanliness**: 
  - All imports (including `fuzzy_matcher.py`) and `sys.path` configurations must be placed strictly at the **top of the file**.
  - Tier 3 (AI Analysis) must be a fully functional recovery loop, not a placeholder.
- **Resilience**: Every action must be wrapped in a try/except block. On failure, a screenshot must be saved to the `screenshots/` directory and a log entry created in `logs/bot.log`.