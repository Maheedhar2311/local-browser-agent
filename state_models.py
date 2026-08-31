from pydantic import BaseModel
from typing import List

from element_models import BrowserElement


class BrowserState(BaseModel):

    title: str

    url: str

    elements: List[BrowserElement]