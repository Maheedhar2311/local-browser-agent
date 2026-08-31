import json
import re

from models import BrowserAction
from state_models import BrowserState
from memory import AgentMemory

from llm import OllamaClient
from prompts import PlannerPrompt


class Planner:

    def __init__(self):

        self.llm = OllamaClient()

    # ==================================================
    # Find a textbox suitable for the task
    # ==================================================

    def find_textbox(
        self,
        state: BrowserState,
        prefer_chat=False,
        prefer_search=False
    ):

        textboxes = [
            element
            for element in state.elements
            if element.type == "textbox"
        ]

        if not textboxes:
            return None

        # ---------------------------------------------
        # Prefer ChatGPT/message textbox
        # ---------------------------------------------

        if prefer_chat:

            for element in textboxes:

                text = (
                    element.text or ""
                ).lower()

                selector = (
                    element.selector or ""
                ).lower()

                if (
                    "chat with chatgpt" in text
                    or "prompt" in selector
                    or "message" in text
                ):

                    return element

        # ---------------------------------------------
        # Prefer search textbox
        # ---------------------------------------------

        if prefer_search:

            for element in textboxes:

                text = (
                    element.text or ""
                ).lower()

                selector = (
                    element.selector or ""
                ).lower()

                if (
                    'name="q"' in selector
                    or "search" in text
                    or "search" in selector
                ):

                    return element

        # ---------------------------------------------
        # Otherwise use first textbox
        # ---------------------------------------------

        return textboxes[0]

    # ==================================================
    # Find a send button
    # ==================================================

    def find_send_button(
        self,
        state: BrowserState
    ):

        for element in state.elements:

            if element.type != "button":
                continue

            text = (
                element.text or ""
            ).lower()

            selector = (
                element.selector or ""
            ).lower()

            if (
                "send message" in text
                or "send" in text
                or "send message" in selector
            ):

                return element

        return None

    # ==================================================
    # Extract search query
    # ==================================================

    def extract_search_query(
        self,
        current_task
    ):

        match = re.search(
            r"search\s+(?:for\s+)?(.+)",
            current_task,
            re.IGNORECASE
        )

        if not match:
            return None

        return match.group(1).strip()

    # ==================================================
    # Extract question/topic from ASK task
    # ==================================================

    def extract_ask_text(
        self,
        current_task
    ):

        # ---------------------------------------------
        # Example:
        #
        # Ask ChatGPT about Amritsar
        #
        # → Tell me about Amritsar
        # ---------------------------------------------

        match = re.search(
            r"ask\s+.+?\s+about\s+(.+)",
            current_task,
            re.IGNORECASE
        )

        if match:

            topic = match.group(1).strip()

            return (
                f"Tell me about {topic}"
            )

        # ---------------------------------------------
        # Example:
        #
        # Ask ChatGPT Amritsar
        # ---------------------------------------------

        match = re.search(
            r"ask\s+.+?\s+(.+)",
            current_task,
            re.IGNORECASE
        )

        if match:

            text = match.group(1).strip()

            if text:

                return text

        return None

    # ==================================================
    # Determine whether this is an ASK task
    # ==================================================

    def is_ask_task(
        self,
        current_task
    ):

        return bool(
            re.search(
                r"\bask\b",
                current_task,
                re.IGNORECASE
            )
        )

    # ==================================================
    # Determine whether this is a SEARCH task
    # ==================================================

    def is_search_task(
        self,
        current_task
    ):

        return bool(
            re.search(
                r"\bsearch\b",
                current_task,
                re.IGNORECASE
            )
        )

    # ==================================================
    # Determine whether memory contains a typed action
    # ==================================================

    def has_typed_action(
        self,
        memory
    ):

        try:

            history = memory.history()

        except Exception:

            history = str(memory)

        return bool(
            re.search(
                r"\btyped\b",
                history,
                re.IGNORECASE
            )
        )

    # ==================================================
    # Determine whether message/search was submitted
    # ==================================================

    def has_submission_action(
        self,
        memory
    ):

        try:

            history = memory.history()

        except Exception:

            history = str(memory)

        history = history.lower()

        return (
            "pressed enter" in history
            or "clicked 'send message'" in history
            or "clicked 'send'" in history
            or "clicked send message" in history
            or "clicked send" in history
        )

    # ==================================================
    # Deterministic ASK planner
    # ==================================================

    def deterministic_ask_plan(
        self,
        current_task,
        state,
        memory
    ):

        if not self.is_ask_task(
            current_task
        ):

            return None

        # ---------------------------------------------
        # If text was already typed, submit it
        # ---------------------------------------------

        if self.has_typed_action(
            memory
        ):

            if self.has_submission_action(
                memory
            ):

                return None

            # Prefer Send Message button
            send_button = (
                self.find_send_button(
                    state
                )
            )

            if send_button:

                return BrowserAction(
                    action="click",
                    element_id=send_button.id
                )

            # Otherwise press Enter
            return BrowserAction(
                action="press_key",
                key="Enter"
            )

        # ---------------------------------------------
        # No text typed yet → find chat textbox
        # ---------------------------------------------

        textbox = self.find_textbox(
            state,
            prefer_chat=True
        )

        if not textbox:

            return None

        ask_text = self.extract_ask_text(
            current_task
        )

        if not ask_text:

            return None

        return BrowserAction(
            action="type",
            element_id=textbox.id,
            text=ask_text
        )

    # ==================================================
    # Deterministic SEARCH planner
    # ==================================================

    def deterministic_search_plan(
        self,
        current_task,
        state,
        memory
    ):

        if not self.is_search_task(
            current_task
        ):

            return None

        # ---------------------------------------------
        # If text was already typed, submit search
        # ---------------------------------------------

        if self.has_typed_action(
            memory
        ):

            if self.has_submission_action(
                memory
            ):

                return None

            return BrowserAction(
                action="press_key",
                key="Enter"
            )

        # ---------------------------------------------
        # Find search textbox
        # ---------------------------------------------

        textbox = self.find_textbox(
            state,
            prefer_search=True
        )

        if not textbox:

            return None

        query = self.extract_search_query(
            current_task
        )

        if not query:

            return None

        return BrowserAction(
            action="type",
            element_id=textbox.id,
            text=query
        )

    # ==================================================
    # Main Planner
    # ==================================================

    async def plan(
        self,
        current_task: str,
        state: BrowserState,
        memory: AgentMemory
    ):

        # =================================================
        # 1. Deterministic ASK handling
        # =================================================

        deterministic_action = (
            self.deterministic_ask_plan(
                current_task,
                state,
                memory
            )
        )

        if deterministic_action:

            print(
                "\n========== "
                "DETERMINISTIC PLANNER "
                "==========\n"
            )

            print(
                deterministic_action
            )

            print(
                "\n=======================================\n"
            )

            return deterministic_action

        # =================================================
        # 2. Deterministic SEARCH handling
        # =================================================

        deterministic_action = (
            self.deterministic_search_plan(
                current_task,
                state,
                memory
            )
        )

        if deterministic_action:

            print(
                "\n========== "
                "DETERMINISTIC PLANNER "
                "==========\n"
            )

            print(
                deterministic_action
            )

            print(
                "\n=======================================\n"
            )

            return deterministic_action

        # =================================================
        # 3. LLM Planner
        # =================================================

        prompt = PlannerPrompt.build(
            current_task=current_task,
            state=state,
            memory=memory
        )

        output = self.llm.generate(
            prompt
        )

        output = (
            output
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )

        print(
            "\n========== "
            "EXECUTION PLANNER "
            "==========\n"
        )

        print(output)

        print(
            "\n=======================================\n"
        )

        # =================================================
        # 4. Parse JSON
        # =================================================

        action_obj = None

        try:

            action = json.loads(
                output
            )

            action_obj = (
                BrowserAction(
                    **action
                )
            )

        except Exception:

            pass

        # =================================================
        # 5. Recovery Parser
        # =================================================

        if action_obj is None:

            # ---------------------------------------------
            # open_url
            # ---------------------------------------------

            match = re.search(
                r"open_url\s+(https?://\S+)",
                output
            )

            if match:

                action_obj = BrowserAction(
                    action="open_url",
                    url=match.group(1)
                )

            # ---------------------------------------------
            # click
            # ---------------------------------------------

            if action_obj is None:

                match = re.search(
                    r"click\s+(\d+)",
                    output,
                    re.IGNORECASE
                )

                if match:

                    action_obj = BrowserAction(
                        action="click",
                        element_id=int(
                            match.group(1)
                        )
                    )

            # ---------------------------------------------
            # type
            # ---------------------------------------------

            if action_obj is None:

                match = re.search(
                    r"type\s+(\d+)\s+(.+)",
                    output,
                    re.IGNORECASE
                )

                if match:

                    action_obj = BrowserAction(
                        action="type",
                        element_id=int(
                            match.group(1)
                        ),
                        text=match.group(2).strip()
                    )

            # ---------------------------------------------
            # press key
            # ---------------------------------------------

            if action_obj is None:

                match = re.search(
                    r"press[_ ]?key\s+(.+)",
                    output,
                    re.IGNORECASE
                )

                if match:

                    action_obj = BrowserAction(
                        action="press_key",
                        key=match.group(1).strip()
                    )

        # =================================================
        # 6. Validate LLM action
        # =================================================

        if action_obj:

            # ---------------------------------------------
            # Never TYPE into non-textbox
            # ---------------------------------------------

            if action_obj.action == "type":

                element = self.find_element_by_id(
                    state,
                    action_obj.element_id
                )

                if (
                    element is None
                    or element.type != "textbox"
                ):

                    action_obj = None

            # ---------------------------------------------
            # Never CLICK textbox
            # ---------------------------------------------

            elif action_obj.action == "click":

                element = self.find_element_by_id(
                    state,
                    action_obj.element_id
                )

                if (
                    element is None
                    or element.type not in (
                        "button",
                        "link"
                    )
                ):

                    action_obj = None

        # =================================================
        # 7. Fallback for SEARCH
        # =================================================

        if (
            action_obj is None
            and self.is_search_task(
                current_task
            )
        ):

            fallback = (
                self.deterministic_search_plan(
                    current_task,
                    state,
                    memory
                )
            )

            if fallback:

                return fallback

        # =================================================
        # 8. Fallback for ASK
        # =================================================

        if (
            action_obj is None
            and self.is_ask_task(
                current_task
            )
        ):

            fallback = (
                self.deterministic_ask_plan(
                    current_task,
                    state,
                    memory
                )
            )

            if fallback:

                return fallback

        # =================================================
        # 9. Final validation
        # =================================================

        if action_obj is None:

            raise Exception(
                "\nPlanner returned invalid "
                "or unsafe output:\n\n"
                f"{output}"
            )

        return action_obj

    # ==================================================
    # Find element by ID
    # ==================================================

    def find_element_by_id(
        self,
        state,
        element_id
    ):

        if element_id is None:

            return None

        for element in state.elements:

            if element.id == element_id:

                return element

        return None