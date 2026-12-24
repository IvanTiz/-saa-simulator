#!/usr/bin/env python3
"""Time per question and Sprint mode test (docs/specs/022-question-timing.md), 360 px phone, light and dark.

Checks: Sprint starts 10 questions with a 20-minute timer and no hints; time spent on a question is
saved in saa_exam and survives a reload ("Sprint in corso"); the result shows the average time, the
slowest questions and the "Più lente" filter; the history says "Sprint"; in practice the time spent
reading the explanation after "Verifica" is not counted; touch targets; no horizontal scroll.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/timing_test.py
"""
import asyncio
import sys
from playwright.async_api import async_playwright

from mapask import tap_next

URL = "http://localhost:8791/index.html"


async def js(page, expr):
    return await page.evaluate(expr)


async def visible(page, sel):
    return await js(page, f"(() => {{const e = document.querySelector('{sel}'); return !!e && !e.closest('.hide') && e.getClientRects().length > 0}})()")


async def answer_current(page):
    multi = await visible(page, "#qMulti")
    need = (3 if "three" in await page.text_content("#qMulti") else 2) if multi else 1  # Choose three: spec 024
    opts = await page.query_selector_all("#opts .opt")
    for i in range(need):
        await opts[i].tap()


async def run(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True,
                                    color_scheme=scheme)
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goSprint').disabled")
    h = await js(page, "document.querySelector('#goSprint').getBoundingClientRect().height")
    if h < 44:
        fail(f"#goSprint: {h:.0f}px high (< 44)")
    if await js(page, "document.documentElement.scrollWidth > window.innerWidth"):
        fail("horizontal scroll on the home page at 360 px")

    # 1. Sprint: 10 questions, 20 minutes, no hints.
    await page.tap("#goSprint")
    await page.wait_for_selector("#exam:not(.hide)")
    if await js(page, "document.querySelector('#qpos').textContent") != "1/10":
        fail("sprint does not have 10 questions")
    timer = await js(page, "document.querySelector('#timer').textContent")
    if timer not in ("20:00", "19:59"):
        fail(f"sprint timer starts at {timer}")
    if await visible(page, "#qDom") or await visible(page, "#qTop"):
        fail("domain or topic visible during the sprint")
    saved = await js(page, "JSON.parse(localStorage.getItem('saa_exam'))")
    if saved.get("k") != "sprint" or saved.get("dur") != 20 * 60000:
        fail(f"saa_exam without sprint kind and duration: k={saved.get('k')} dur={saved.get('dur')}")

    # 2. About 1.5 s on question 1, then move on: the time is saved.
    await answer_current(page)
    await page.wait_for_timeout(1500)
    await tap_next(page)
    ms0 = (await js(page, "JSON.parse(localStorage.getItem('saa_exam'))"))["items"][0]["ms"]
    if not 1300 <= ms0 <= 5000:
        fail(f"time on question 1 is {ms0} ms, expected about 1500")

    # 3. Reload: "Sprint in corso", resume keeps the time already spent.
    await answer_current(page)
    await page.reload()
    await page.wait_for_function("!document.querySelector('#goSprint').disabled")
    card = await js(page, "document.querySelector('#resume').textContent")
    if "Sprint in corso" not in card:
        fail(f"resume card after reload: {card!r}")
    await page.tap("#resGo")
    await page.wait_for_selector("#exam:not(.hide)")
    if (await js(page, "JSON.parse(localStorage.getItem('saa_exam'))"))["items"][0]["ms"] < ms0:
        fail("time of question 1 lost after resuming")

    # 4. Hand in: average, slowest questions, "Più lente" filter, history label.
    await page.tap("#finish")
    await page.tap("#rvSubmit")
    await page.tap("#rvYes")
    await page.wait_for_selector("#res:not(.hide)")
    slow = await js(page, "document.querySelector('#slow').textContent")
    if "Media:" not in slow or "#1 · 0:0" not in slow:
        fail(f"time section: {slow!r}")
    await page.select_option("#filt", "s")
    first = await js(page, "document.querySelector('#rev .item .meta').textContent")
    if "#1" not in first or "⏱" not in first:
        fail(f"'Più lente' filter does not start with question 1: {first!r}")
    btn = await page.query_selector("#slow [data-slow]")
    h = await js(page, "document.querySelector('#slow [data-slow]').getBoundingClientRect().height")
    if h < 44:
        fail(f"slow question button: {h:.0f}px high (< 44)")
    await btn.tap()
    if await js(page, "document.querySelector('#filt').value") != "a":
        fail("tapping a slow question does not show all questions")
    hist = await js(page, "JSON.parse(localStorage.getItem('saa_hist'))[0]")
    if hist.get("m") != "Sprint" or hist.get("n") != 10:
        fail(f"history entry: {hist}")
    if await js(page, "document.documentElement.scrollWidth > window.innerWidth"):
        fail("horizontal scroll on the result page at 360 px")

    # 5. Practice: reading the explanation after "Verifica" does not count.
    await page.tap("#home2")
    await page.select_option("#pN", "10")
    await page.tap("#goPrac")
    await answer_current(page)
    await page.wait_for_timeout(1000)
    await page.tap("#check")
    await page.wait_for_timeout(2500)
    await tap_next(page)
    await page.tap("#finish")
    await page.tap("#cYes")
    await page.wait_for_selector("#res:not(.hide)")
    await page.select_option("#filt", "a")
    tag = await js(page, "[...document.querySelectorAll('#rev .item .tag')].map(t => t.textContent).find(t => t.startsWith('⏱')) || ''")
    if tag not in ("⏱ 0:01", "⏱ 0:02"):
        fail(f"practice time includes the explanation: {tag!r}")

    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()


async def main() -> int:
    failures = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for scheme in ("light", "dark"):
            await run(browser, scheme, failures)
        await browser.close()
    for f in failures:
        print("FAIL", f)
    print("OK" if not failures else f"{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
