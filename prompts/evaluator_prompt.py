from prompts import BasePrompt


class EvaluatorPrompt:

    @staticmethod
    def build(
        goal,
        state
    ):

        return f"""
You are a browser goal evaluator.

Goal

{goal}

Current URL

{state.url}

Current Title

{state.title}

Return ONLY

YES

or

NO
"""