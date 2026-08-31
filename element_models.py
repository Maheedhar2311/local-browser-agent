from pydantic import BaseModel


class BrowserElement(BaseModel):

    id: int

    type: str

    text: str

    selector: str