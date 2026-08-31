from element_models import BrowserElement


class DOMService:

    def __init__(self, browser):

        self.browser = browser

    async def extract_interactive_elements(self):

        page = self.browser.page

        script = """
() => {

    const elements = [];

    const selector =
        "a,button,input,textarea,select,[role='button']";

    document.querySelectorAll(selector).forEach((el, index) => {

        const style = window.getComputedStyle(el);

        if (
            style.display === "none" ||
            style.visibility === "hidden"
        )
            return;

        const rect = el.getBoundingClientRect();

        if (rect.width === 0 || rect.height === 0)
            return;

        elements.push({

            id: index + 1,

            tag: el.tagName.toLowerCase(),

            text:
                (el.innerText || "").trim(),

            placeholder:
                el.placeholder || "",

            aria:
                el.getAttribute("aria-label") || "",

            name:
                el.getAttribute("name") || "",

            type:
                el.getAttribute("type") || "",

            role:
                el.getAttribute("role") || ""

        });

    });

    return elements;

}
"""

        data = await page.evaluate(script)

        browser_elements = []

        for item in data:

            selector = self.build_selector(item)

            text = (
                item["text"]
                or item["placeholder"]
                or item["aria"]
                or item["name"]
                or item["tag"]
            )

            browser_elements.append(

                BrowserElement(
                    id=item["id"],
                    type=item["tag"],
                    text=text,
                    selector=selector
                )

            )

        return browser_elements

    def build_selector(self, item):

        tag = item["tag"]

        if item["name"]:

            return f'{tag}[name="{item["name"]}"]'

        if item["aria"]:

            return f'{tag}[aria-label="{item["aria"]}"]'

        if item["placeholder"]:

            return f'{tag}[placeholder="{item["placeholder"]}"]'

        if item["text"]:

            return f"text={item['text']}"

        return tag