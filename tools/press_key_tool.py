from .base_tool import BaseTool


class PressKeyTool(BaseTool):

    name = "press_key"

    def __init__(self, browser):

        self.browser = browser

    async def execute(
        self,
        action,
        state
    ):

        await self.browser.press_key(
            action.key
        )