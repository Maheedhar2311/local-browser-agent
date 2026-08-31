from pydantic import BaseModel, Field


class TaskPlan(BaseModel):

    steps: list[str] = Field(default_factory=list)


class TaskState(BaseModel):

    current_step: int = 0

    completed: bool = False

    def get_current_step(
        self,
        plan: TaskPlan
    ) -> str | None:

        if self.current_step >= len(plan.steps):
            return None

        return plan.steps[self.current_step]

    def advance(
        self,
        plan: TaskPlan
    ):

        self.current_step += 1

        if self.current_step >= len(plan.steps):
            self.completed = True