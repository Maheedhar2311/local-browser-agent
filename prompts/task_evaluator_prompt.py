from prompts import BasePrompt


class TaskEvaluatorPrompt:

    @staticmethod
    def build(
        current_task,
        state,
        memory
    ):

        return f"""
You are an expert browser task evaluator.

Your job is to determine whether the CURRENT TASK has been completed.

----------------------------------------

CURRENT TASK

{current_task}

----------------------------------------

CURRENT PAGE

URL:
{state.url}

Title:
{state.title}

----------------------------------------

RECENT ACTIONS

{memory.history()}

----------------------------------------
Rules

1. Look at the current task.

2. Look at the current page.

3. Look at the recent browser actions.

4. Return EXACTLY one word.

YES

or

NO

5. Do NOT explain.

6. Do NOT return JSON.

7. Do NOT return markdown.

8. Do NOT return punctuation.

9. Do NOT return any additional text.

Examples

Task:
Open the Playwright website

Current URL:
https://playwright.dev

Answer:
YES

------------------------

Task:
Navigate to the documentation page

Current URL:
https://playwright.dev

Answer:
NO

------------------------

Task:
Navigate to the documentation page

Current URL:
https://playwright.dev/docs/intro

Answer:
YES

{BasePrompt.rules()}
"""