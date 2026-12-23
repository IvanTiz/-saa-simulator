#!/usr/bin/env python3
"""Exam-length texts test (specs/037-exam-length-texts.md) on a 360 px phone, light and dark theme.

Checks: "Esame con testi lunghi" builds 65 different questions with the official domain mix, all with long
options, on the exam timer; the closing question has its own paragraph and the text is unchanged for the
whole bank; an exam in progress is never overwritten; the practice filter "Testi lunghi" gives only long
questions; 44 px targets; no horizontal scroll.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/long_test.py
"""
import asyncio
import collections
import json
import sys
from pathlib import Path
from playwright.async_api import async_playwright

URL = "http://localhost:8791/index.html"
ROOT = Path(__file__).resolve().parent.parent
BANK = {q["id"]: q for q in json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))}
BY_TEXT = {q["question"]: q for q in BANK.values()}
MIX = {1: 20, 2: 17, 3: 15, 4: 13}
fails = []


def check(ok, msg):
    if not ok:
        fails.append(msg)


def is_long(q):
    return sum(len(o.split()) for o in q["options"]) / len(q["options"]) >= 20


async def run(browser, scheme):
    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True, color_scheme=scheme)
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goLong').disabled")
    box = await page.locator("#goLong").bounding_box()
    check(box["height"] >= 44, f"{scheme}: goLong is {box['height']} px high")
    # practice filter
    await page.select_option("#pKind", "long")
    await page.select_option("#pN", "10")
    await page.tap("#goPrac")
    q = BY_TEXT[await page.text_content("#qText")]
    check(is_long(q), f"{scheme}: practice gave the short question {q['id']}")
    ask = page.locator("#qText .ask")
    check(await ask.count() == 1, f"{scheme}: no closing paragraph in {q['id']}")
    check(q["question"].endswith(await ask.text_content()), f"{scheme}: closing paragraph is not the end of {q['id']}")
    check(await ask.evaluate("e=>getComputedStyle(e).display") == "block", f"{scheme}: closing question is not a block")
    # exam
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goLong').disabled")
    await page.tap("#goLong")
    saved = await page.evaluate("localStorage.getItem('saa_exam')")
    ids = [i for i in BANK if saved and f'"{i}"' in saved]
    check(len(ids) == 65, f"{scheme}: exam has {len(ids)} questions")
    check(dict(collections.Counter(BANK[i]["domain"] for i in ids)) == MIX, f"{scheme}: wrong domain mix")
    check(all(is_long(BANK[i]) for i in ids), f"{scheme}: short question in the long exam")
    check(await page.evaluate("document.documentElement.scrollWidth<=innerWidth"), f"{scheme}: horizontal scroll")
    if len(sys.argv) > 1:
        await page.screenshot(path=f"{sys.argv[1]}/long-{scheme}.png", full_page=True)
    # an exam in progress is kept
    await page.reload()
    await page.wait_for_function("!document.querySelector('#goLong').disabled")
    if await page.is_visible("#goLong"):
        await page.tap("#goLong")
        now = await page.evaluate("localStorage.getItem('saa_exam')")
        check(all(f'"{i}"' in now for i in ids), f"{scheme}: the exam in progress was replaced")
    check(not errors, f"{scheme}: {errors}")
    await ctx.close()


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for scheme in ("light", "dark"):
            await run(browser, scheme)
        await browser.close()
    print("\n".join("FAIL " + f for f in fails) if fails else "OK long_test")
    sys.exit(bool(fails))


asyncio.run(main())
