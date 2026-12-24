"""Shared step of the Playwright tests: "Avanti", answering No if the app asks about the map (spec 040)."""


async def tap_next(page):
    await page.tap("#next")
    if await page.evaluate("!!document.querySelector('#sheet:not(.hide) [data-go] [data-na=no]')"):
        await page.tap("#sheet [data-na=no]")
