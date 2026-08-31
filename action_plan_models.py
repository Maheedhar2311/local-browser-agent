from pydantic import BaseModel, Field
from models import BrowserAction


class ActionPlan(BaseModel):
    """
    A sequence of browser actions to accomplish
    the current task.
    """

    actions: list[BrowserAction] = Field(
        default_factory=list
    )