from pydantic import BaseModel

from models import BrowserAction


class PlannerOutput(BaseModel):

    reasoning: str

    action: BrowserAction