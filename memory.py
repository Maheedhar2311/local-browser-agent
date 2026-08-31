from dataclasses import dataclass


@dataclass
class MemoryEntry:

    action: str

    observation: str


class AgentMemory:

    def __init__(self):

        self.entries = []

    def add(
        self,
        action: str,
        observation: str
    ):

        self.entries.append(

            MemoryEntry(

                action=action,

                observation=observation

            )

        )

    def history(self):

        if len(self.entries) == 0:

            return "No previous actions."

        history = ""

        for i, entry in enumerate(
            self.entries,
            start=1
        ):

            history += (

                f"Step {i}\n"

                f"Action: {entry.action}\n"

                f"Observation:\n"

                f"{entry.observation}\n\n"

            )

        return history