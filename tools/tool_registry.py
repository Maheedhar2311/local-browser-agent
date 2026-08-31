from .open_url_tool import OpenURLTool
from .click_tool import ClickTool
from .type_tool import TypeTool
from .press_key_tool import PressKeyTool


class ToolRegistry:

    def __init__(self, browser):

        self.tools = {

            "open_url": OpenURLTool(browser),

            "click": ClickTool(browser),

            "type": TypeTool(browser),

            "press_key": PressKeyTool(browser)

        }

    async def execute(
        self,
        action,
        state
    ):

        tool = self.tools.get(
            action.action
        )

        if tool is None:

            raise Exception(
                f"Unknown tool {action.action}"
            )

        await tool.execute(
            action,
            state
        )