from pydantic import BaseModel


class Reflection(BaseModel):

    reason: str

    suggestion: str

    confidence: float