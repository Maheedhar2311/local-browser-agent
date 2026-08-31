import logging
from .base_tool import BaseTool

logger = logging.getLogger(__name__)


class ClickTool(BaseTool):

    name = "click"

    def __init__(self, browser):

        self.browser = browser

    async def execute(
        self,
        action,
        state
    ):

        for element in state.elements:

            if element.id == action.element_id:
                logger.info("Executing click on element id=%s text=%s selector=%s", element.id, element.text, element.selector)
                await self.browser.click(
                    element.selector
                )

                return

        raise Exception(
            f"Element {action.element_id} not found."
        )