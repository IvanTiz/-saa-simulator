#!/usr/bin/env python3
"""Readiness panel test (docs/specs/020-readiness.md) on a 360 px phone, light and dark theme.

Checks: exam date set and changed from the panel and saved in saa_date; countdown; the four
readiness checks with a seeded "ready" state; today's plan (questions target from the days left,
exam done today); the "last days" plan; touch targets and no horizontal scroll.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/ready_test.py
"""
import asyncio
import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path
from playwright.async_api import async_playwright

URL = "http://localhost:8791/index.html"
BANK = json.loads((Path(__file__).resolve().parent.parent / "public" / "bank.json").read_text(encoding="utf-8"))
TOPICS = json.loads((Path(__file__).resolve().parent.parent / "public" / "topics.json").read_text(encoding="utf-8"))
TODAY = date.today()


def iso(days):
    return (TODAY + timedelta(days=days)).isoformat()


async def open_app(browser, scheme, seed):
    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True,
                                    color_scheme=scheme)
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    if seed:
        await ctx.add_init_script(
            "if(!sessionStorage.getItem('seeded')){sessionStorage.setItem('seeded','1');"
            + "".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(json.dumps(v))});" for k, v in seed.items())
            + "}")
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    return ctx, page, errors


async def run(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    # 1. Fresh browser: date input, nothing reached; save a date 20 days ahead.
    ctx, page, errors = await open_app(browser, scheme, None)
    if "0/9" not in await page.text_content("#rdVerdict"):
        fail(f"fresh verdict: {await page.text_content('#rdVerdict')!r}")
    for sel in ("#rdDate", "#rdSave"):
        h = await page.evaluate(f"document.querySelector('{sel}').getBoundingClientRect().height")
        if h < 44:
            fail(f"{sel}: {h:.0f}px high (< 44)")
    await page.fill("#rdDate", iso(20))
    await page.tap("#rdSave")
    if await page.text_content("#rdCd") != "Esame tra 20 giorni":
        fail(f"countdown: {await page.text_content('#rdCd')!r}")
    if await page.evaluate("JSON.parse(localStorage.getItem('saa_date'))") != iso(20):
        fail("saa_date not saved")
    # Spec 032: no daily plan; the exam item of the final stage says when the last exam was done.
    if await page.locator("#rdPlan").count() or "mai fatto" not in await page.text_content("#rdExam"):
        fail(f"final stage with 20 days left: {await page.text_content('#rdExam')!r}")
    # Change the date: the input comes back with the saved value.
    await page.tap("#rdEdit")
    if await page.input_value("#rdDate") != iso(20):
        fail("change date: input without the saved date")
    await page.fill("#rdDate", iso(2))
    await page.tap("#rdSave")
    if await page.get_attribute("#rdExam [data-act]", "data-act") != "final":
        fail("2 days left: the final stage does not propose the final exam")
    h = await page.evaluate("document.querySelector('#rdEdit').getBoundingClientRect().height")
    if h < 44:
        fail(f"#rdEdit: {h:.0f}px high (< 44)")
    if await page.evaluate("document.documentElement.scrollWidth > window.innerWidth"):
        fail("horizontal scroll at 360 px")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()

    # 2. Seeded "ready" state: 3 exams averaging 780, 85% of the bank seen with 80% right first time,
    #    every topic at 80%, an exam done today.
    t = TODAY.strftime("%d/%m") + " 09:00"
    seen = BANK[: math.ceil(len(BANK) * 0.85)]
    seed = {
        "saa_ver": 2,
        "saa_date": iso(12),
        "saa_hist": [{"t": t, "m": "Esame", "c": 57, "n": 65, "s": 780},  # 88% right: also meets the 85% target (spec 025)
                     {"t": "01/12 20:00", "m": "Esame", "c": 56, "n": 65, "s": 760},
                     {"t": "28/11 20:00", "m": "Esame", "c": 58, "n": 65, "s": 800}],
        "saa_q": {q["id"]: {"n": 1, "c": 1, "f": 0 if i % 5 == 0 else 1, "r": 0, "d": ""} for i, q in enumerate(seen)},
        "saa_topic": {k: {"c": 8, "n": 10} for k in TOPICS},
        # spec 032: every domain stage done (all ticks, a domain check at 80%)
        "saa_path": {"end": iso(5), "start": iso(-30), "v": {str(d): 80 for d in range(1, 5)},
                     "done": {**{f"{x}:{k}": True for k in TOPICS for x in "sl"}, **{f"p:{d}": True for d in range(1, 5)}}},
    }
    ctx, page, errors = await open_app(browser, scheme, seed)
    verdict = await page.text_content("#rdVerdict")
    if not verdict.startswith("Sì"):
        fail(f"ready state verdict: {verdict!r} / {await page.text_content('#rdChecks')!r}")
    if "780" not in await page.text_content("#rdChecks"):
        fail("average of the last 3 exams not shown")
    if "fatto oggi" not in await page.text_content("#rdExam"):
        fail(f"final stage after an exam today: {await page.text_content('#rdExam')!r}")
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
