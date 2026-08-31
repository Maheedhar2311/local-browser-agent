import json

from llm import OllamaClient
from prompts import TaskPlannerPrompt
from task_models import TaskPlan


class TaskPlanner:

    def __init__(self):

        self.llm = OllamaClient()

    async def create_plan(self, goal):

        prompt = TaskPlannerPrompt.build(goal)

        output = self.llm.generate(prompt)

        output = output.replace("```json", "")
        output = output.replace("```", "")
        output = output.strip()

        print("\n========== TASK PLAN ==========\n")
        print(output)
        print("\n===============================\n")

        plan = json.loads(output)

        # Post-process task steps to prefer Bing where examples or the user's
        # goal referenced Google. This makes the agent open Bing for searches.
        try:
            steps = plan.get('steps', [])
            new_steps = []
            for s in steps:
                if isinstance(s, str):
                    # Replace standalone 'Google' with 'Bing' (case-sensitive common form)
                    s = s.replace('Google', 'Bing')
                    s = s.replace('google', 'bing')
                new_steps.append(s)
            plan['steps'] = new_steps
        except Exception:
            pass

        return TaskPlan(**plan)