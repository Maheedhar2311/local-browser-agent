import asyncio

from task_planner import TaskPlanner


async def main():

    planner = TaskPlanner()

    plan = await planner.create_plan(
        "Open Google, search Browser Use and open the documentation."
    )

    print(plan)


asyncio.run(main())