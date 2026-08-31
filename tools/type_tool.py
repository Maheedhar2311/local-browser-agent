import logging
from .base_tool import BaseTool

logger = logging.getLogger(__name__)


class TypeTool(BaseTool):

    name = "type"

    def __init__(self, browser):

        self.browser = browser

    async def execute(
        self,
        action,
        state
    ):

        # -----------------------------------
        # Find the selected element
        # -----------------------------------

        selected_element = None

        for element in state.elements:

            if element.id == action.element_id:

                selected_element = element
                break

        if selected_element is None:

            raise Exception(
                f"Element {action.element_id} not found."
            )

        # -----------------------------------
        # Validate planner decision
        # -----------------------------------

        if selected_element.type != "textbox":

            raise Exception(
                "\nPlanner selected a non-textbox element.\n"
                f"Element ID   : {selected_element.id}\n"
                f"Element Type : {selected_element.type}\n"
                f"Element Text : {selected_element.text}\n"
                "Typing is only allowed on TEXTBOX elements."
            )

        # -----------------------------------
        # Execute typing
        # -----------------------------------

        logger.info("Typing '%s' into '%s' (selector=%s)", action.text, selected_element.text, selected_element.selector)

        # If the planner typed a URL (or something that looks like a domain),
        # navigate directly instead of performing a search in the page.
        text = action.text.strip()
        is_url = False

        if text.startswith("http://") or text.startswith("https://") or text.startswith("www."):
            is_url = True
        else:
            # Simple heuristic: contains a dot and no spaces -> likely a domain
            if "." in text and " " not in text:
                is_url = True

        if is_url:
            # Ensure protocol is present
            url = text if text.startswith("http://") or text.startswith("https://") else f"https://{text}"
            logger.info("Detected URL-like text; navigating to %s", url)
            await self.browser.open_url(url)
            return

        await self.browser.type(
            selected_element.selector,
            action.text
        )

        # If we just typed into a search box (name="q") or are on Google/Bing,
        # press Enter to submit the search. This prevents the planner from
        # clicking unrelated links instead of submitting the query.
        try:
            sel = selected_element.selector or ""
            url = (await self.browser.get_current_url()) or ""

            if (
                'name="q"' in sel
                or 'input[name="q"]' in sel
                or 'textarea[name="q"]' in sel
                or 'google.com' in url.lower()
                or 'bing.com' in url.lower()
            ):
                # Short delay to allow input to settle
                await self.browser.page.wait_for_timeout(250)
                logger.info("Detected search box or search engine page — pressing Enter to submit search")
                await self.browser.press_key('Enter')

                # After pressing Enter, wait briefly for navigation or visible search results.
                # If no clear search-results URL/title/text appears, fall back to directly
                # navigating to Bing's search results page for the query. This reduces
                # false negatives where the page doesn't submit the form or dynamic
                # widgets block result rendering.
                try:
                    import asyncio
                    import urllib.parse

                    wait_seconds = 6
                    found = False

                    for _ in range(int(wait_seconds * 2)):
                        await asyncio.sleep(0.5)
                        try:
                            url = (await self.browser.get_current_url()) or ""
                        except Exception:
                            url = ""
                        try:
                            title = (await self.browser.get_title()) or ""
                        except Exception:
                            title = ""
                        try:
                            visible = (await self.browser.get_visible_text()) or ""
                        except Exception:
                            visible = ""

                        u = url.lower()
                        t = title.lower()
                        v = visible.lower()
                        q = action.text.lower()

                        if ('bing.com/search' in u) or ('google.com/search' in u):
                            found = True
                            break
                        if q in t or q in v or 'youtube' in v:
                            found = True
                            break

                    if not found:
                        logger.info("Search results not detected after Enter; navigating directly to Bing search URL")
                        query = urllib.parse.quote_plus(action.text)
                        search_url = f"https://www.bing.com/search?q={query}"
                        await self.browser.open_url(search_url)

                    # At this point we should be on a search results page (either from
                    # the Enter submission or the direct Bing fallback). Attempt to
                    # click the first organic search result to 'enter' the destination
                    # (e.g., YouTube) since the user requested opening the top result.
                    try:
                        # small pause to allow result anchors to render
                        await asyncio.sleep(0.8)

                        selectors = [
                            'li.b_algo h2 a',                # Bing organic result
                            'ol#b_results li.b_algo h2 a',   # alternate Bing results container
                            'a[href^="https://www.youtube.com/"]',
                            'a:has-text("YouTube")',
                            'div#b_results a[href^="http"]'
                        ]

                        clicked = False
                        for s in selectors:
                            try:
                                locator = self.browser.page.locator(s)
                                count = await locator.count()
                                if count and await locator.nth(0).is_visible():
                                    logger.info("Clicking first search result using selector: %s", s)
                                    await self.browser.click(s)
                                    clicked = True
                                    break
                            except Exception as e:
                                logger.debug("Selector %s check failed: %s", s, e)

                        if not clicked:
                            logger.debug("No search-result selector matched to click the first result.")
                    except Exception as exc:
                        logger.debug("Error while attempting to click first search result: %s", exc)

                except Exception as exc:
                    logger.debug("Error during post-Enter search fallback: %s", exc)
        except Exception as exc:
            logger.debug("Error while attempting automatic Enter press: %s", exc)