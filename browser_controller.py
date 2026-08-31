import logging
import os
from playwright.async_api import async_playwright

logger = logging.getLogger(__name__)


class BrowserController:

    def __init__(self):
        self.playwright = None
        self.context = None
        self.page = None
        # Persistent profile directory
        self.user_data_dir = os.path.join(os.getcwd(), "playwright_user_data")

    async def launch_browser(self):
        logger.info("Launching browser with persistent profile (headful)")

        os.makedirs(self.user_data_dir, exist_ok=True)

        self.playwright = await async_playwright().start()

        # Use a common desktop user-agent to reduce bot fingerprinting
        user_agent = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/116.0.0.0 Safari/537.36"
        )

        args = [
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
            "--disable-dev-shm-usage",
        ]

        # Launch a persistent context so cookies/consent persist across runs
        self.context = await self.playwright.chromium.launch_persistent_context(
            self.user_data_dir,
            headless=False,
            args=args,
            user_agent=user_agent,
            viewport={"width": 1280, "height": 800},
            locale="en-US",
        )

        # Reduce automation footprint in pages
        try:
            await self.context.add_init_script(
                """
                Object.defineProperty(navigator, 'webdriver', {get: () => false});
                Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']});
                Object.defineProperty(navigator, 'plugins', {get: () => [1,2,3]});
                // Mock permissions query to reduce fingerprinting
                const _origPerm = navigator.permissions && navigator.permissions.query;
                if (_origPerm) {
                    navigator.permissions.query = (parameters) => (
                        parameters.name === 'notifications' ? Promise.resolve({ state: 'denied' }) : _origPerm(parameters)
                    );
                }
                """
            )
        except Exception as exc:
            logger.debug("Failed to add init script: %s", exc)

        try:
            await self.context.set_extra_http_headers({"accept-language": "en-US,en;q=0.9"})
        except Exception:
            pass

        pages = self.context.pages
        self.page = pages[0] if pages else await self.context.new_page()

    async def open_url(self, url: str):
        logger.info("Navigating to %s", url)
        await self.page.goto(url)

        # After navigation, try to dismiss common consent/privacy dialogs
        # (e.g., Google cookie/privacy consent) so the agent can continue.
        consent_selectors = [
            'button:has-text("I agree")',
            'button:has-text("Accept all")',
            'button#L2AGLb',
            'input[type="button"][value="I agree"]',
            'button[aria-label="Accept"]',
            'button[aria-label="Agree"]',
            'text="I agree"',
            'text="Accept all"'
        ]

        try:
            # Check main frame and any child frames (consent dialogs are often iframes)
            frames = [self.page] + list(self.page.frames)

            for frame in frames:
                for sel in consent_selectors:
                    try:
                        locator = frame.locator(sel)
                        count = await locator.count()
                        if count and await locator.nth(0).is_visible():
                            logger.info("Dismissing consent dialog using selector: %s", sel)
                            await locator.nth(0).click()
                            # give the page a short moment to settle after dismissing
                            await self.page.wait_for_timeout(500)
                            raise StopIteration
                    except StopIteration:
                        break
                    except Exception as exc:
                        # ignore selector-specific errors and continue
                        logger.debug("Consent selector %s raised: %s", sel, exc)
                        continue
                else:
                    continue
                break
        except Exception as exc:
            # If anything goes wrong while attempting to dismiss, ignore and continue
            logger.debug("Error while attempting to dismiss consent dialogs: %s", exc)

    async def get_title(self):
        return await self.page.title()

    async def get_current_url(self):
        return self.page.url

    async def human_wait(self, min_ms: int = 80, max_ms: int = 300):
        """Pause for a short randomized interval to simulate human delay."""
        import random
        delay = random.randint(min_ms, max_ms)
        logger.debug("Human wait for %sms", delay)
        await self.page.wait_for_timeout(delay)

    async def human_move_to_selector(self, selector: str):
        """Move mouse in small steps to the center of the element identified by selector.
        Falls back to a simple hover if bounding box cannot be obtained.
        """
        import random
        try:
            locator = self.page.locator(selector)
            box = await locator.bounding_box()
            if not box:
                # fallback to hover
                await self.page.hover(selector)
                return

            center_x = box["x"] + box["width"] / 2
            center_y = box["y"] + box["height"] / 2

            # Number of intermediate steps
            steps = random.randint(3, 7)

            for i in range(steps):
                # interpolate towards center with small random jitter
                frac = (i + 1) / steps
                jitter_x = random.uniform(-box["width"] * 0.05, box["width"] * 0.05)
                jitter_y = random.uniform(-box["height"] * 0.05, box["height"] * 0.05)
                x = center_x * frac + (center_x * (1 - frac)) + jitter_x
                y = center_y * frac + (center_y * (1 - frac)) + jitter_y
                await self.page.mouse.move(x, y)
                await self.page.wait_for_timeout(random.randint(20, 120))

        except Exception as exc:
            logger.debug("human_move_to_selector fallback/failed: %s", exc)
            try:
                await self.page.hover(selector)
            except Exception:
                pass

    async def click(self, selector: str):
        logger.info("Clicking selector: %s", selector)
        # Move mouse to the element in a human-like way, then click via mouse
        try:
            await self.human_move_to_selector(selector)
            await self.human_wait(50, 180)
            # Try mouse click at the element center
            try:
                locator = self.page.locator(selector)
                box = await locator.bounding_box()
                if box:
                    cx = box["x"] + box["width"] / 2
                    cy = box["y"] + box["height"] / 2
                    await self.page.mouse.click(cx, cy)
                    logger.debug("Clicked by mouse at %s,%s", cx, cy)
                    return
            except Exception as exc:
                logger.debug("Mouse click by coordinates failed: %s", exc)

            # Fallback to high-level click
            await self.page.click(selector)
        except Exception as exc:
            logger.debug("Click failed for selector %s: %s", selector, exc)
            raise

    async def type(self, selector: str, text: str):
        logger.info("Filling selector %s with text: %s", selector, text)
        import random
        # Focus the element with human-like movement and click
        try:
            await self.human_move_to_selector(selector)
            await self.human_wait(60, 200)
            try:
                # Click to focus
                await self.page.mouse.click(0, 0)
            except Exception:
                pass

            # Use playright's type with a per-character delay to simulate human typing
            delay = random.randint(50, 160)
            try:
                await self.page.click(selector)
                await self.page.keyboard.type(text, delay=delay)
                logger.debug("Typed text with per-character delay=%sms", delay)
                return
            except Exception as exc:
                logger.debug("Keyboard.type failed: %s", exc)

            # Fallback to fill
            await self.page.fill(selector, text)
        except Exception as exc:
            logger.debug("Type failed for selector %s: %s", selector, exc)
            raise

    async def press_key(self, key: str):
        logger.info("Pressing key: %s", key)
        # Small delay to mimic human pause before pressing a key
        await self.human_wait(40, 140)
        await self.page.keyboard.press(key)
        await self.human_wait(40, 120)

    async def get_visible_text(self):
        return await self.page.locator("body").inner_text()

    async def take_screenshot(self, path: str):
        await self.page.screenshot(path=path)

    async def close_browser(self):
        logger.info("Closing browser")
        try:
            if self.context:
                await self.context.close()
        except Exception:
            pass
        try:
            if self.playwright:
                await self.playwright.stop()
        except Exception:
            pass

        # Clear references so the controller can be reused to relaunch later
        try:
            self.page = None
            self.context = None
            self.playwright = None
        except Exception:
            pass