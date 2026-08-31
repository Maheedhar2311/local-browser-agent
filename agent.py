from browser_controller import BrowserController
from state_extractor import StateExtractor
from planner import Planner
from task_evaluator import TaskEvaluator
from memory import AgentMemory
from retry_manager import RetryManager

from task_planner import TaskPlanner
from navigation_planner import NavigationPlanner
from task_models import TaskState

from tools import ToolRegistry


class BrowserAgent:

    def __init__(self, goal: str):

        self.goal = goal

        # ---------------------------------
        # Browser
        # ---------------------------------

        self.browser = BrowserController()

        # ---------------------------------
        # State
        # ---------------------------------

        self.extractor = StateExtractor(
            self.browser
        )

        # ---------------------------------
        # Planners
        # ---------------------------------

        self.navigation_planner = (
            NavigationPlanner()
        )

        self.task_planner = (
            TaskPlanner()
        )

        self.planner = (
            Planner()
        )

        # ---------------------------------
        # Tool Registry
        # ---------------------------------

        self.executor = ToolRegistry(
            self.browser
        )

        # ---------------------------------
        # Evaluator
        # ---------------------------------

        self.task_evaluator = (
            TaskEvaluator()
        )

        # ---------------------------------
        # Memory
        # ---------------------------------

        self.memory = AgentMemory()

        # ---------------------------------
        # Retry
        # ---------------------------------

        self.retry_manager = RetryManager()

    # ==================================================
    # Find element from current state
    # ==================================================

    def find_element(
        self,
        state,
        element_id
    ):

        for element in state.elements:

            if element.id == element_id:
                return element

        return None

    # ==================================================
    # Create Observation
    # ==================================================

    def create_observation(
        self,
        state
    ):

        return (
            f"Current URL: {state.url}\n"
            f"Page Title: {state.title}\n"
            f"Visible Elements: "
            f"{len(state.elements)}"
        )

    # ==================================================
    # Create Action Description
    # ==================================================

    def create_action_description(
        self,
        action,
        state
    ):

        if action.action == "click":

            element = self.find_element(
                state,
                action.element_id
            )

            if element:

                return (
                    f"Clicked '{element.text}'"
                )

            return (
                f"Clicked element "
                f"{action.element_id}"
            )

        elif action.action == "type":

            element = self.find_element(
                state,
                action.element_id
            )

            if element:

                return (
                    f"Typed '{action.text}' "
                    f"into '{element.text}'"
                )

            return (
                f"Typed '{action.text}' "
                f"into element "
                f"{action.element_id}"
            )

        elif action.action == "open_url":

            return (
                f"Opened {action.url}"
            )

        elif action.action == "press_key":

            return (
                f"Pressed {action.key}"
            )

        return action.action

    # ==================================================
    # Main Run
    # ==================================================

    async def run(self, keep_browser_open: bool = False):

        print(
            "\n========== "
            "Browser Agent Started "
            "==========\n"
        )

        try:

            # ==========================================
            # Launch Browser (only if not already launched)
            # ==========================================

            if not getattr(self.browser, 'context', None):
                await self.browser.launch_browser()
            else:
                print("Reusing existing browser context.")

            # ==========================================
            # Navigation Planner
            # ==========================================

            navigation = await (
                self.navigation_planner.plan(
                    self.goal
                )
            )

            print(
                "\n========== NAVIGATION PLAN ==========\n"
            )

            print(navigation)

            print(
                "\n=====================================\n"
            )

            # ==========================================
            # Open Starting URL
            # ==========================================

            print(
                "\n========== START URL ==========\n"
            )

            print(navigation.url)

            print(
                "\n===============================\n"
            )

            await self.browser.open_url(
                navigation.url
            )

            try:

                await self.browser.page.wait_for_load_state(
                    "networkidle"
                )

            except Exception:

                pass

            # ==========================================
            # Create Task Plan
            # ==========================================

            task_plan = await (
                self.task_planner.create_plan(
                    self.goal
                )
            )

            print(
                "\n========== TASK PLAN ==========\n"
            )

            print(task_plan)

            print(
                "\n===============================\n"
            )

            for i, step in enumerate(
                task_plan.steps,
                start=1
            ):

                print(
                    f"{i}. {step}"
                )

            print(
                "\n===============================\n"
            )

            # ==========================================
            # Task State
            # ==========================================

            task_state = TaskState()

            iteration = 1

            MAX_ITERATIONS = 30

            # ==========================================
            # Agent Loop
            # ==========================================

            while (
                not task_state.completed
                and iteration <= MAX_ITERATIONS
            ):

                current_task = (
                    task_state.get_current_step(
                        task_plan
                    )
                )

                if current_task is None:
                    break

                print(
                    f"\n========== "
                    f"ITERATION {iteration} "
                    f"==========\n"
                )

                print(
                    f"Current Task : "
                    f"{current_task}\n"
                )

                # ======================================
                # OBSERVE
                # ======================================

                state = await (
                    self.extractor.extract()
                )

                print(state)

                # ======================================
                # IMPORTANT:
                # Check whether task is ALREADY DONE
                # BEFORE asking planner for an action.
                # ======================================

                already_completed = await (
                    self.task_evaluator.evaluate(
                        current_task,
                        state,
                        self.memory
                    )
                )

                print(
                    f"\nTask Already Completed? "
                    f"{already_completed}\n"
                )

                if already_completed:

                    print(
                        f"\n✓ Task already satisfied: "
                        f"{current_task}\n"
                    )

                    self.retry_manager.success()

                    task_state.advance(
                        task_plan
                    )

                    iteration += 1

                    continue

                # ======================================
                # PLAN ACTION
                # ======================================

                action = await self.planner.plan(
                    current_task,
                    state,
                    self.memory
                )

                print(
                    "\n========== "
                    "EXECUTION PLANNER "
                    "==========\n"
                )

                print(action)

                print(
                    "\n=======================================\n"
                )

                # ======================================
                # Build description BEFORE execution
                # ======================================

                action_description = (
                    self.create_action_description(
                        action,
                        state
                    )
                )

                print(
                    "\n========== EXECUTION ==========\n"
                )

                print(action)

                # ======================================
                # EXECUTE
                # ======================================

                try:

                    await self.executor.execute(
                        action,
                        state
                    )

                except Exception as error:

                    print(
                        "\n========== "
                        "EXECUTION ERROR "
                        "==========\n"
                    )

                    print(str(error))

                    print(
                        "\n======================================\n"
                    )

                    self.memory.add(
                        f"Failed: "
                        f"{action_description}",
                        f"Execution error: {error}"
                    )

                    self.retry_manager.failure()

                    print(
                        f"Retry Count: "
                        f"{self.retry_manager.retry_count}/"
                        f"{self.retry_manager.max_retry}\n"
                    )

                    if self.retry_manager.exceeded:

                        print(
                            "\n========== "
                            "RETRY LIMIT REACHED "
                            "==========\n"
                        )

                        print(
                            f"Current task: "
                            f"{current_task}"
                        )

                        break

                    iteration += 1

                    continue

                # ======================================
                # Wait for navigation
                # ======================================

                try:

                    await self.browser.page.wait_for_load_state(
                        "networkidle"
                    )

                except Exception:

                    pass

                # ======================================
                # OBSERVE AFTER ACTION
                # ======================================

                new_state = await (
                    self.extractor.extract()
                )

                # ======================================
                # MEMORY
                # ======================================

                observation = (
                    self.create_observation(
                        new_state
                    )
                )

                self.memory.add(
                    action_description,
                    observation
                )

                print(
                    "\n========== MEMORY ==========\n"
                )

                print(
                    self.memory.history()
                )

                print(
                    "\n============================\n"
                )

                # ======================================
                # EVALUATE AFTER ACTION
                # ======================================

                completed = await (
                    self.task_evaluator.evaluate(
                        current_task,
                        new_state,
                        self.memory
                    )
                )

                print(
                    f"Task Completed? "
                    f"{completed}\n"
                )

                # ======================================
                # SUCCESS
                # ======================================

                if completed:

                    print(
                        f"\n✓ Completed Task : "
                        f"{current_task}\n"
                    )

                    self.retry_manager.success()

                    task_state.advance(
                        task_plan
                    )

                # ======================================
                # FAILURE
                # ======================================

                else:

                    self.retry_manager.failure()

                    print(
                        f"Retry Count: "
                        f"{self.retry_manager.retry_count}/"
                        f"{self.retry_manager.max_retry}\n"
                    )

                    if self.retry_manager.exceeded:

                        print(
                            "\n========== "
                            "RETRY LIMIT REACHED "
                            "==========\n"
                        )

                        print(
                            "Current task could not "
                            "be completed."
                        )

                        break

                iteration += 1

            # ==========================================
            # EXIT
            # ==========================================

            if iteration > MAX_ITERATIONS:

                print(
                    "\n========== "
                    "MAX ITERATIONS REACHED "
                    "==========\n"
                )

            elif task_state.completed:

                print(
                    "\n========== "
                    "ALL TASKS COMPLETED "
                    "==========\n"
                )

            else:

                print(
                    "\n========== "
                    "AGENT STOPPED "
                    "==========\n"
                )

        finally:

            # ==========================================
            # Close browser unless caller requested it remain open
            # (the main program may reuse the browser for follow-up instructions)
            # ==========================================

            if not keep_browser_open:
                try:
                    await self.browser.close_browser()
                except Exception:
                    pass
            else:
                # If keeping browser open, just log that control is returning to caller
                print("Browser left open for follow-up instructions.")