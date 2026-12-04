#!/usr/bin/env python3
"""Smoke test on a phone viewport with touch: answers must be registered and graded.

Setup (once):  pip install playwright && python -m playwright install chromium
Run:           python3 -m http.server 8791 --directory public   (in another terminal)
               python3 tests/smoke_test.py
"""
import asyncio
import sys
from playwright.async_api import async_playwright

URL = "http://localhost:8791/index.html"


async def main() -> int:
    failures = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for scheme in ("light", "dark"):
            ctx = await browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True,
                                            is_mobile=True, color_scheme=scheme)
            page = await ctx.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            await page.goto(URL)
            await page.wait_for_function("!document.querySelector('#goPrac').disabled")
            await page.tap("#goPrac")
            for n in range(8):
                multi = not await page.evaluate("document.querySelector('#qMulti').classList.contains('hide')")
                need = 2 if multi else 1
                for idx in range(need):
                    opts = await page.query_selector_all("#opts .opt")
                    await opts[idx + 1].tap()
                    await page.wait_for_timeout(80)
                selected = await page.evaluate("document.querySelectorAll('#opts .opt.sel').length")
                info = await page.evaluate("document.querySelector('#pickInfo').textContent")
                if selected != need:
                    failures.append(f"[{scheme}] q{n}: {selected} options marked, expected {need}")
                if not info:
                    failures.append(f"[{scheme}] q{n}: no 'answer registered' message")
                if await page.evaluate("document.querySelector('#check').disabled"):
                    failures.append(f"[{scheme}] q{n}: Verifica still disabled after answering")
                await page.tap("#check")
                verdict = await page.evaluate("document.querySelector('#exp b')?.textContent || ''")
                if not verdict.startswith(("Corretta", "Sbagliata")):
                    failures.append(f"[{scheme}] q{n}: no verdict shown")
                await page.tap("#next")
            failures += [f"[{scheme}] page error: {e}" for e in errors]
            await ctx.close()
        await browser.close()
    for f in failures:
        print("FAIL", f)
    print("OK" if not failures else f"{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
