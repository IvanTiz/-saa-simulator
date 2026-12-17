#!/usr/bin/env python3
"""Notes gaps test (specs/029-notes-gaps) on a 360 px phone, light and dark theme.

Checks: each question of the block q-0971–q-0976 can be practised, shows its mini-lesson (in place of the English explanation)
and its study explanation; the FAQ f-024–f-027 that correct the notes are listed in the glossary;
no horizontal scroll at 360 px.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/notes_test.py
"""
import asyncio
import json
import sys
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = "http://localhost:8791/index.html"
BANK = json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))
BY_ID = {q["id"]: q for q in BANK}
BY_TEXT = {q["question"]: q for q in BANK}
LEARN = json.loads((ROOT / "public" / "learn.json").read_text(encoding="utf-8"))
NEW = [f"q-{n:04d}" for n in range(971, 977)]
FAQ_NEW = [f"f-{n:03d}" for n in range(24, 28)]


async def js(page, expr):
    return await page.evaluate(expr)


async def open_app(browser, scheme):
    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True,
                                    color_scheme=scheme)
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    await page.wait_for_function("!document.querySelector('#tabGl').classList.contains('hide')")
    return ctx, page, errors


async def goto_question(page, qid):
    await page.select_option("#pTop", BY_ID[qid]["topic"])
    await page.select_option("#pN", "999")
    await page.tap("#goPrac")
    await page.wait_for_selector("#exam:not(.hide)")
    total = await js(page, "document.querySelectorAll('#grid button').length")
    for _ in range(total):
        if BY_TEXT[await page.text_content("#qText")]["id"] == qid:
            return True
        await page.tap("#next")
    return False


async def run(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    ctx, page, errors = await open_app(browser, scheme)
    for qid in NEW:
        q = BY_ID[qid]
        await page.goto(URL)
        await page.wait_for_function("!document.querySelector('#tabGl').classList.contains('hide')")
        if not await goto_question(page, qid):
            fail(f"{qid}: not found in practice of topic {q['topic']}")
            continue
        for k in q["answers"]:
            await page.tap(f"#opts .opt[data-k='{k}']")
        await page.tap("#check")
        exp = await page.text_content("#exp")
        if LEARN["questions"][qid]["simple"][:40].replace("**", "") not in exp:
            fail(f"{qid}: mini-lesson not shown")
        if LEARN["questions"][qid]["rule"][:30] not in exp:
            fail(f"{qid}: mini-lesson rule not shown")
        await page.tap("#exp [data-study]")
        await page.wait_for_selector("#sheet:not(.hide)")
        await page.wait_for_function("!!document.querySelector('#shB .st') || /non disponibile/.test(document.querySelector('#shB').textContent)")
        main = json.loads((ROOT / "public" / "study" / f"{qid}.json").read_text(encoding="utf-8"))["main"]
        if main not in await page.text_content("#sheet"):
            fail(f"{qid}: study explanation not shown")
        if await js(page, "document.documentElement.scrollWidth > 361"):
            fail(f"{qid}: horizontal scroll in the study sheet")
        await page.tap("#shX")
    # FAQ that correct the notes.
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#tabGl').classList.contains('hide')")
    await page.tap('#tabs button[data-v="gl"]')
    await page.tap("#glTabs [data-gt='f']")
    faqs = await js(page, "[...document.querySelectorAll('#glList details.faq summary')].map(s=>s.textContent)")
    for f in FAQ_NEW:
        if not any(LEARN["faq"][f]["q"] in s for s in faqs):
            fail(f"{f}: FAQ not listed in the glossary")
    if await js(page, "document.documentElement.scrollWidth > 361"):
        fail("horizontal scroll in the glossary")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()


async def main():
    failures = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for scheme in ("light", "dark"):
            await run(browser, scheme, failures)
        await browser.close()
    for f in failures:
        print("FAIL", f)
    print("OK" if not failures else f"{len(failures)} failure(s)")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    asyncio.run(main())
