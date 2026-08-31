from pydantic import BaseModel


class TaskResult(BaseModel):

    completed: bool

    confidence: float

    reason: str