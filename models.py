from pydantic import BaseModel
from typing import Optional


class BrowserAction(BaseModel):

    action: str

    element_id: Optional[int] = None

    url: Optional[str] = None

    text: Optional[str] = None

    key: Optional[str] = None