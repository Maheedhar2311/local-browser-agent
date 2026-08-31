from pydantic import BaseModel

from state_models import BrowserState


class Transition(BaseModel):

    action: str

    previous_state: BrowserState

    current_state: BrowserState