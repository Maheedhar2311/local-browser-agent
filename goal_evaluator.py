from llm import OllamaClient
from prompts import EvaluatorPrompt


class GoalEvaluator:

    def __init__(self):

        self.llm = OllamaClient()

    async def evaluate(
        self,
        goal,
        state
    ):

        prompt = EvaluatorPrompt.build(
            goal,
            state
        )

        output = self.llm.generate(prompt)

        output = output.strip().upper()

        print("\n========== GOAL EVALUATOR ==========")
        print(output)
        print("====================================\n")

        return output.startswith("YES")