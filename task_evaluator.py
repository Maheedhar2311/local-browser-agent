import json

from llm import OllamaClient
from prompts import TaskEvaluatorPrompt


class TaskEvaluator:

    def __init__(self):

        self.llm = OllamaClient()

    # ==================================================
    # Check whether memory contains evidence
    # ==================================================

    def memory_contains(
        self,
        memory_text,
        phrase
    ):

        return phrase.lower() in memory_text.lower()

    # ==================================================
    # Deterministic evaluation
    # ==================================================

    def deterministic_evaluate(
        self,
        current_task,
        state,
        memory
    ):

        task = current_task.lower()

        try:

            memory_text = memory.history()

        except Exception:

            memory_text = str(memory)

        memory_lower = memory_text.lower()

        current_url = (
            state.url or ""
        ).lower()

        # ==============================================
        # OPEN WEBSITE TASKS
        # ==============================================

        if (
            task.startswith("open ")
            or task.startswith("navigate to ")
        ):

            if "chatgpt" in task:

                return (
                    "chatgpt.com" in current_url
                )

            if "google" in task:

                return (
                    "google.com" in current_url
                )

            if "bing" in task:

                return (
                    "bing.com" in current_url
                )

            return None

        # ==============================================
        # SEARCH TASKS
        # ==============================================

        if "search for" in task:

            typed = (
                "typed" in memory_lower
            )

            if not typed:

                return False

            submitted = (
                "pressed enter" in memory_lower
                or "clicked 'google search'" in memory_lower
                or "clicked 'search'" in memory_lower
                or "clicked 'search submit'" in memory_lower
            )

            if not submitted:

                return False

            # If the browser is still on a search engine,
            # submitted evidence is enough.
            if (
                "google.com" in current_url
                or "bing.com" in current_url
            ):

                return True

            return True

        # ==============================================
        # ASK / SEND MESSAGE TASKS
        # ==============================================

        if (
            task.startswith("ask ")
            or "ask chatgpt" in task
            or "send" in task
            or "message" in task
        ):

            typed = (
                "typed" in memory_lower
            )

            if not typed:

                return False

            submitted = (
                "pressed enter" in memory_lower
                or "clicked 'send message'" in memory_lower
                or "clicked 'send'" in memory_lower
            )

            if not submitted:

                return False

            if "chatgpt" in task:

                if "chatgpt.com" not in current_url:

                    return False

            return True

        return None

    # ==================================================
    # LLM Evaluation
    # ==================================================

    async def llm_evaluate(
        self,
        current_task,
        state,
        memory
    ):

        try:

            prompt = TaskEvaluatorPrompt.build(
                current_task,
                state,
                memory
            )

            output = (
                self.llm.generate(
                    prompt
                )
                .strip()
            )

        except Exception as exc:

            print(
                "\n========== TASK EVALUATOR ERROR =========="
            )

            print(
                "LLM evaluation failed."
            )

            print(
                f"Reason: {exc}"
            )

            print(
                "Returning False so the agent can continue."
            )

            print(
                "==========================================\n"
            )

            return False

        print(
            "\n========== TASK EVALUATOR =========="
        )

        print(output)

        print(
            "====================================\n"
        )

        # ------------------------------------------
        # Plain YES / NO
        # ------------------------------------------

        clean_output = output.strip().upper()

        if clean_output == "YES":

            return True

        if clean_output == "NO":

            return False

        # ------------------------------------------
        # JSON
        # ------------------------------------------

        try:

            data = json.loads(output)

            if "RESULT" in data:

                return (
                    str(
                        data["RESULT"]
                    ).upper()
                    == "YES"
                )

            if "COMPLETED" in data:

                return bool(
                    data["COMPLETED"]
                )

        except Exception:

            pass

        # ------------------------------------------
        # Unknown response
        # ------------------------------------------

        return False

    # ==================================================
    # Main Evaluation
    # ==================================================

    async def evaluate(
        self,
        current_task,
        state,
        memory
    ):

        deterministic_result = (
            self.deterministic_evaluate(
                current_task,
                state,
                memory
            )
        )

        # If deterministic evaluation knows the answer,
        # do not call the LLM.
        if deterministic_result is not None:

            print(
                "\n========== "
                "DETERMINISTIC EVALUATION "
                "=========="
            )

            print(
                f"Task : {current_task}"
            )

            print(
                f"Result : "
                f"{deterministic_result}"
            )

            print(
                "======================================\n"
            )

            return deterministic_result

        # Use LLM only when deterministic evaluation
        # cannot determine the result.
        return await self.llm_evaluate(
            current_task,
            state,
            memory
        )