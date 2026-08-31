from prompts import BasePrompt


class ReflectionPrompt:

    @staticmethod
    def build(
        current_task,
        memory,
        state
    ):

        return f"""
You are an expert browser debugging agent.

Current Task

{current_task}

Current URL

{state.url}

Memory

{memory.history()}

Explain why the task failed.

Return JSON

{{
    "reason":"",
    "suggestion":"",
    "confidence":0.0
}}

{BasePrompt.rules()}
"""