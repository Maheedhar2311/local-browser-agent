from .base_tool import BaseTool


class OpenURLTool(BaseTool):

    name = "open_url"

    def __init__(self, browser):

        self.browser = browser

    async def execute(
        self,
        action,
        state
    ):

        await self.browser.open_url(
            action.url
        )