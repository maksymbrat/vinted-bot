import asyncio
import os

from aiogram import Bot
from playwright.async_api import async_playwright

TOKEN = os.getenv("TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

SEARCH_URL = "ТВОЯ_VINTED_ССИЛКА"

CHECK_DELAY = 20

bot = Bot(token=TOKEN)

seen = set()


async def get_items(page):

    await page.goto(
        SEARCH_URL,
        wait_until="domcontentloaded"
    )

    await page.wait_for_selector(
        "a[href*='/items/']",
        timeout=15000
    )

    elements = await page.query_selector_all(
        "a[href*='/items/']"
    )

    items = []

    for el in elements[:20]:

        try:

            link = await el.get_attribute("href")
            title = await el.inner_text()

            if link and "/items/" in link:

                full_link = (
                    "https://www.vinted.pl" + link
                )

                items.append({
                    "title": title.strip(),
                    "link": full_link
                })

        except:
            pass

    return items


async def watcher():

    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=True
        )

        page = await browser.new_page()

        while True:

            try:

                items = await get_items(page)

                for item in items:

                    if item["link"] not in seen:

                        seen.add(item["link"])

                        text = (
                            f"🔥 NEW ITEM\n\n"
                            f"{item['title']}\n\n"
                            f"{item['link']}"
                        )

                        await bot.send_message(
                            chat_id=CHAT_ID,
                            text=text
                        )

                await asyncio.sleep(CHECK_DELAY)

            except Exception as e:

                print("ERROR:", e)

                await asyncio.sleep(5)


asyncio.run(watcher())