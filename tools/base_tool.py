from abc import ABC, abstractmethod


class BaseTool(ABC):

    name = ""

    @abstractmethod
    async def execute(
        self,
        action,
        state
    ):
        pass