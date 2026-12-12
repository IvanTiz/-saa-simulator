#!/usr/bin/env python3
"""Study explanation test (specs/027-study-explanations, quickstart.md) on a 360 px phone, light and dark theme.

Scenario 9: progress that contains deleted question ids (out-of-scope answers replaced in spec 027)
must not break the app: no page errors, the deleted id is not in the review list, a saved exam
with it is dropped instead of resumed.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/study_expl_test.py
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
DELETED = "q-0518"


async def js(page, expr):
    return await page.evaluate(expr)


async def open_app(browser, scheme, seed=None):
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


async def deleted_ids(browser, scheme, failures):
    """Scenario 9 of quickstart.md."""
    def fail(msg):
        failures.append(f"[{scheme}] deleted ids: {msg}")

    if DELETED in BY_ID:
        fail(f"{DELETED} is still in bank.json")
    keep = BANK[0]["id"]
    item = {"id": DELETED, "o": [0, 1, 2, 3], "sel": [], "f": False, "ms": 0}
    seed = {
        "saa_ver": 2,
        "saa_wrong": [DELETED, keep],
        "saa_q": {DELETED: {"n": 2, "c": 0, "f": 0, "r": 1, "d": "2026-12-01"},
                  keep: {"n": 1, "c": 0, "f": 0, "r": 1, "d": "2026-12-01"}},
        "saa_exam": {"v": 1, "end": 4102444800000, "cur": 0, "k": "exam", "dur": 7800000, "items": [item]},
    }
    ctx, page, errors = await open_app(browser, scheme, seed)
    if await js(page, "document.querySelector('#wrongN').textContent") != "1":
        fail("review counter must ignore the deleted id")
    if await js(page, "!document.querySelector('#resume').classList.contains('hide')"):
        fail("a saved exam with a deleted id is offered for resume")
    if await js(page, "localStorage.getItem('saa_exam')") is not None:
        fail("the saved exam with a deleted id is still stored")
    await page.tap("#goWrong")
    await page.wait_for_selector("#exam:not(.hide)")
    shown = await js(page, "document.querySelector('#qText').textContent")
    if shown != BY_ID[keep]["question"]:
        fail("review must propose only the existing question")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()


async def main():
    failures = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for scheme in ("light", "dark"):
            await deleted_ids(browser, scheme, failures)
        await browser.close()
    for f in failures:
        print("FAIL", f)
    print("OK" if not failures else f"{len(failures)} failure(s)")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    asyncio.run(main())
