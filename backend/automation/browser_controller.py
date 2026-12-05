import asyncio

from playwright.async_api import async_playwright


class BrowserController:

    def __init__(self):
        self.playwright = None
        self.browser = None
        self.page = None

    async def start(self):
        """Launch Chromium browser."""

        self.playwright = await async_playwright().start()

        self.browser = await self.playwright.chromium.launch(
            executable_path="C:\\Program Files\\BraveSoftware\\Brave-Browser\\Application\\brave.exe",
            headless=False
        )

        self.page = await self.browser.new_page()

        print("Charlie browser started successfully!")

    async def open_website(self, url: str):
        """Navigate to a website."""

        if not url.startswith(("http://", "https://")):
            raise ValueError("Only HTTP and HTTPS URLs are allowed.")

        if self.page is None:
            raise RuntimeError("Browser has not been started.")

        await self.page.goto(url)

        return {
            "status": "success",
            "url": self.page.url,
            "title": await self.page.title()
        }

    async def type_text(self, selector: str, text: str):
        """Enter text into an input field."""

        await self.page.locator(selector).fill(text)

        return "Text entered successfully."

    async def click_element(self, selector: str):
        """Click a webpage element."""

        await self.page.locator(selector).click()

        return "Element clicked successfully."

    async def press_key(self, selector: str, key: str):
        """Press a keyboard key on an element."""

        await self.page.locator(selector).press(key)

        return "Key pressed successfully."

    async def get_page_text(self):
        """Read visible text from the webpage."""

        return await self.page.locator("body").inner_text()

    async def take_screenshot(self, filename="browser_screenshot.png"):
        """Capture a screenshot of the webpage."""

        await self.page.screenshot(
            path=filename,
            full_page=True
        )

        return f"Screenshot saved as {filename}"

    async def check_human_verification(self):
        """Check whether the page may require human verification."""

        page_text = (await self.get_page_text()).lower()

        indicators = [
            "verify you are human",
            "unusual traffic",
            "complete the captcha",
            "security verification",
            "robot or human"
        ]

        return any(
            indicator in page_text
            for indicator in indicators
        )

    async def wait_for_human_verification(self):
        """Pause automation for manual human verification."""

        if await self.check_human_verification():

            print("\nHuman verification detected!")
            print("Please complete the verification in Chromium.")

            await asyncio.to_thread(
                input,
                "Press Enter after completing verification..."
            )

            print("Resuming browser automation...")

        return "Verification check completed."

    async def close(self):
        """Close browser and release resources."""

        if self.browser:
            await self.browser.close()

        if self.playwright:
            await self.playwright.stop()

        print("Charlie browser closed.")