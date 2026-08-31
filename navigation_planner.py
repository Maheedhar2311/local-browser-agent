import json

from llm import OllamaClient
from navigation_models import NavigationDecision
from prompts import NavigationPrompt


class NavigationPlanner:

    def __init__(self):

        self.llm = OllamaClient()

    async def plan(
        self,
        goal: str
    ) -> NavigationDecision:

        prompt = NavigationPrompt.build(goal)

        print(
            "\n========== NAVIGATION PROMPT ==========\n"
        )

        print(prompt)

        print(
            "\n=======================================\n"
        )

        output = self.llm.generate(prompt)

        output = output.replace(
            "```json",
            ""
        )

        output = output.replace(
            "```",
            ""
        )

        output = output.strip()

        print(
            "\n========== NAVIGATION PLAN ==========\n"
        )

        print(output)

        print(
            "\n=====================================\n"
        )

        # ==========================================
        # Parse JSON
        # ==========================================

        try:

            data = json.loads(output)

        except json.JSONDecodeError:

            print(
                "WARNING: Invalid JSON returned "
                "by Navigation Planner."
            )

            # Check if model returned only URL
            if (
                output.startswith("http://")
                or output.startswith("https://")
            ):

                return NavigationDecision(
                    url=output
                )

            print(
                "Using fallback URL."
            )

            return NavigationDecision(
                url="https://www.bing.com"
            )

        # ==========================================
        # Validate URL
        # ==========================================

        url = data.get("url")

        if (
            not url
            or not isinstance(url, str)
            or not url.strip()
        ):

            print(
                "WARNING: Navigation Planner "
                "returned no valid URL."
            )

            print(
                "Returned data:",
                data
            )

            return NavigationDecision(
                url="https://www.bing.com"
            )

        url = url.strip()

        # ==========================================
        # Google -> Bing
        # ==========================================

        if (
            "google" in url.lower()
            or "google" in goal.lower()
        ):

            print(
                "Mapping Google to Bing."
            )

            return NavigationDecision(
                url="https://www.bing.com"
            )

        # ==========================================
        # Success
        # ==========================================

        return NavigationDecision(
            url=url
        )