import difflib
import asyncio

async def find_best_match_by_text(page, selector: str, target_text: str, cutoff: float = 0.2):
    """
    סורק אלמנטים בדף באמצעות Playwright ומחזיר Locator לאלמנט הכי דומה לטקסט המטרה.
    
    :param page: אובייקט ה-Page של Playwright
    :param selector: הסלקטור הכללי לחיפוש (למשל 'button' או 'a')
    :param target_text: הטקסט שאנחנו מחפשים (למשל 'אזור אישי')
    :param cutoff: רמת דמיון מינימלית (0 עד 1)
    :return: Playwright Locator הכי מתאים או None
    """
    # 1. Direct match: attributes and inner text
    locators = page.locator(selector)
    count = await locators.count()
    choices = {}
    for i in range(count):
        loc = locators.nth(i)
        try:
            # Check attributes
            attrs = ['id', 'name', 'placeholder', 'aria-label']
            attr_texts = []
            for attr in attrs:
                val = await loc.get_attribute(attr)
                if val:
                    attr_texts.append(val.strip())
            # Check inner text
            try:
                text = await loc.inner_text()
                if text:
                    attr_texts.append(text.strip())
            except Exception:
                pass
            for t in attr_texts:
                choices[t] = loc
        except Exception:
            continue
    # Try direct match
    matches = difflib.get_close_matches(target_text, choices.keys(), n=1, cutoff=cutoff)
    if matches:
        best_text = matches[0]
        return choices[best_text]

    # 2. Sibling/Beside match: look for label/span/div siblings with the text
    # For each element, check siblings for the target text
    for i in range(count):
        loc = locators.nth(i)
        try:
            parent = loc.locator('..')
            siblings = parent.locator('label, span, div')
            siblings_count = await siblings.count()
            for j in range(siblings_count):
                sib = siblings.nth(j)
                try:
                    sib_text = await sib.inner_text()
                    if sib_text and target_text in sib_text:
                        return loc
                except Exception:
                    continue
        except Exception:
            continue

    # 3. Label association: label[for] matches input id
    # Only for input/textarea selectors
    if selector in ['input', 'textarea'] or selector.startswith('input') or selector.startswith('textarea'):
        labels = page.locator('label')
        label_count = await labels.count()
        for i in range(label_count):
            label = labels.nth(i)
            try:
                label_text = await label.inner_text()
                if label_text and target_text in label_text:
                    label_for = await label.get_attribute('for')
                    if label_for:
                        input_by_id = page.locator(f'{selector}[id="{label_for}"]')
                        if await input_by_id.count() > 0:
                            return input_by_id
            except Exception:
                continue

    return None