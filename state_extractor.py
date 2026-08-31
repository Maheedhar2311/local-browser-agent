from state_models import BrowserState
from element_models import BrowserElement


class StateExtractor:

    def __init__(self, browser):
        self.browser = browser

    async def extract(self):

        title = await self.browser.get_title()
        url = await self.browser.get_current_url()

        elements = await self.extract_elements()

        return BrowserState(
            title=title,
            url=url,
            elements=elements
        )

    async def extract_elements(self):

        elements = []
        element_id = 1

        page = self.browser.page

        locator = page.locator(
            "a, button, input, textarea"
        )

        count = await locator.count()

        for i in range(count):

            try:

                element = locator.nth(i)

                # ---------------------------------
                # Visibility
                # ---------------------------------

                if not await element.is_visible():
                    continue

                # ---------------------------------
                # Basic information
                # ---------------------------------

                tag = await element.evaluate(
                    "(el) => el.tagName.toLowerCase()"
                )

                text = ""

                if tag in ["a", "button"]:
                    try:
                        text = (
                            await element.inner_text()
                        ).strip()
                    except Exception:
                        text = ""

                placeholder = await element.get_attribute(
                    "placeholder"
                )

                aria = await element.get_attribute(
                    "aria-label"
                )

                name = await element.get_attribute(
                    "name"
                )

                input_type = await element.get_attribute(
                    "type"
                )

                if input_type:
                    input_type = input_type.lower()

                # ---------------------------------
                # Ignore hidden inputs
                # ---------------------------------

                if input_type == "hidden":
                    continue

                # ---------------------------------
                # Determine element type
                # ---------------------------------

                if tag == "a":

                    element_type = "link"

                elif tag == "button":

                    element_type = "button"

                elif tag == "textarea":

                    element_type = "textbox"

                elif tag == "input":

                    # -----------------------------
                    # Real text-entry inputs
                    # -----------------------------

                    if input_type in (
                        None,
                        "",
                        "text",
                        "search",
                        "email",
                        "password",
                        "url",
                        "tel",
                        "number"
                    ):

                        element_type = "textbox"

                    # -----------------------------
                    # Button-like inputs
                    # -----------------------------

                    elif input_type in (
                        "submit",
                        "button",
                        "reset",
                        "image"
                    ):

                        element_type = "button"

                    # -----------------------------
                    # Other inputs
                    # -----------------------------

                    else:

                        continue

                else:

                    continue

                # ---------------------------------
                # Determine display text
                # ---------------------------------

                display_text = (
                    text
                    or aria
                    or placeholder
                    or name
                    or input_type
                    or tag
                )

                display_text = display_text.strip()

                if not display_text:
                    continue

                # ---------------------------------
                # Build reliable selector
                # ---------------------------------

                selector = None

                # =================================
                # TEXTAREA
                # =================================

                if tag == "textarea":

                    if name:

                        selector = (
                            f'textarea[name="{name}"]'
                        )

                    elif aria:

                        selector = (
                            f'textarea[aria-label="{aria}"]'
                        )

                    elif placeholder:

                        selector = (
                            f'textarea[placeholder="{placeholder}"]'
                        )

                    else:

                        selector = "textarea"

                # =================================
                # INPUT
                # =================================

                elif tag == "input":

                    if name:

                        selector = (
                            f'input[name="{name}"]'
                        )

                    elif aria:

                        selector = (
                            f'input[aria-label="{aria}"]'
                        )

                    elif placeholder:

                        selector = (
                            f'input[placeholder="{placeholder}"]'
                        )

                    else:

                        selector = (
                            f'input[type="{input_type}"]'
                            if input_type
                            else "input"
                        )

                # =================================
                # BUTTON
                # =================================

                elif tag == "button":

                    if aria:

                        selector = (
                            f'button[aria-label="{aria}"]'
                        )

                    elif name:

                        selector = (
                            f'button[name="{name}"]'
                        )

                    elif text:

                        selector = f"text={text}"

                    else:

                        continue

                # =================================
                # LINK
                # =================================

                elif tag == "a":

                    if aria:

                        selector = (
                            f'a[aria-label="{aria}"]'
                        )

                    elif name:

                        selector = (
                            f'a[name="{name}"]'
                        )

                    elif text:

                        selector = f"text={text}"

                    else:

                        continue

                # ---------------------------------
                # Final selector validation
                # ---------------------------------

                if not selector:
                    continue

                # Never allow an empty text selector
                if selector == "text=":
                    continue

                # ---------------------------------
                # Create BrowserElement
                # ---------------------------------

                elements.append(
                    BrowserElement(
                        id=element_id,
                        type=element_type,
                        text=display_text,
                        selector=selector
                    )
                )

                element_id += 1

            except Exception:

                continue

        return elements