import asyncio
import logging

from agent import BrowserAgent


# Configure logging for the agent. Logs are written to both the console and
# a file named agent.log in the working directory.
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(name)s: %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('agent.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


async def main():

    # Initial instruction
    goal = input("\nEnter your instruction:\n> ").strip()

    if not goal:
        logger.error("Instruction cannot be empty.")
        return

    logger.info("Starting agent with goal: %s", goal)

    # Create a single agent instance and keep the browser open between runs
    agent = BrowserAgent(goal)

    # Run the first instruction and keep the browser open for follow-ups
    await agent.run(keep_browser_open=True)

    # Enter a simple REPL for follow-up instructions. The browser remains open
    # until the user issues a stop command (case-insensitive). The following
    # commands will stop the agent and close the browser:
    #   - stop
    #   - exit
    #   - quit
    #   - no
    #   - nothing
    #   - no other task
    #   - no other task or anything else
    #   - done
    stop_commands = {
        'stop', 'exit', 'quit', 'no', 'nothing', 'no other task',
        'no other task or anything else', 'done', 'no more'
    }

    while True:
        follow = input("\nEnter follow-up instruction (or type 'stop' to end):\n> ").strip()
        if not follow:
            print("Empty input — please enter an instruction or 'stop' to exit.")
            continue

        lower = follow.lower().strip()

        # Treat several phrases as stop commands. Also allow inputs that start
        # with 'no other task' as an intention to stop.
        if lower in stop_commands or lower.startswith('no other task'):
            print("Shutting down agent and closing browser per your command.")
            try:
                await agent.browser.close_browser()
            except Exception:
                pass
            break

        # Otherwise, reuse the same agent instance, update goal and run again.
        agent.goal = follow
        print(f"\nRunning follow-up instruction: {follow}\n")
        try:
            await agent.run(keep_browser_open=True)
        except Exception as e:
            logger.exception("Error while running follow-up instruction: %s", e)
            # Keep browser open for debugging or allow user to stop

    print("Agent terminated.")


if __name__ == "__main__":
    asyncio.run(main())