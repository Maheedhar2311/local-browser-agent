from models import BrowserAction


class ActionExecutor:

    def __init__(self, browser):
        self.browser = browser

    async def execute(
        self,
        action: BrowserAction,
        state
    ):

        if action.action == "open_url":

            await self.browser.open_url(action.url)

        elif action.action == "click":

            element = self.find_element(
                state,
                action.element_id
            )

            await self.browser.click(
                element.selector
            )

        elif action.action == "type":

            element = self.find_element(
                state,
                action.element_id
            )

            await self.browser.type(
                element.selector,
                action.text
            )

        elif action.action == "press_key":

            await self.browser.press_key(
                action.key
            )

        else:

            raise Exception(
                f"Unknown Action : {action.action}"
            )

    def find_element(
        self,
        state,
        element_id
    ):

        for element in state.elements:

            if element.id == element_id:

                return element

        raise Exception(
            f"Element {element_id} not found."
        )