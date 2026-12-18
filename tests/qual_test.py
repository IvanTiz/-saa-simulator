#!/usr/bin/env python3
"""Qualifier statistics test (specs/031-qualifier-stats/spec.md) on a 360 px phone, light and dark theme.

Checks: home section "Qualificatori" from seeded saa_q (only qualifiers with at least 5 answers, weakest
first, percentage and seen/total questions), button "Pratica su questo qualificatore" only under 70%,
the button starts a practice on that qualifier with the other filters reset; the "Qualificatore" filter
of "Pratica mirata" (alone and combined with the domain); no section without data; no new progress keys;
44 px targets; no horizontal scroll.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/qual_test.py
"""
import asyncio
import json
import sys
from pathlib import Path
from playwright.async_api import async_playwright

URL = "http://localhost:8791/index.html"
ROOT = Path(__file__).resolve().parent.parent
BANK = json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))
BY_TEXT = {q["question"]: q for q in BANK}
TOT = {k: sum(q["qual"] == k for q in BANK) for k in ("cost", "overhead", "secure", "available", "performance", "fastest")}


async def js(page, expr):
    return await page.evaluate(expr)


async def open_app(browser, scheme, seed=None):
    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True, color_scheme=scheme)
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    if seed:
        await ctx.add_init_script(
            "if(!sessionStorage.getItem('seeded')){sessionStorage.setItem('seeded','1');"
            + "".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(json.dumps(v))});" for k, v in seed.items()) + "}")
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    return ctx, page, errors


async def current(page):
    return BY_TEXT[await page.text_content("#qText")]


async def run(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    # No data: no section.
    ctx, page, errors = await open_app(browser, scheme)
    if (await page.text_content("#quals")).strip():
        fail("qualifier section shown without answers")
    # Practice filter: qualifier alone, then with domain 4.
    for _ in range(3):
        await page.select_option("#pQual", "overhead")
        await page.tap("#goPrac")
        q = await current(page)
        if q["qual"] != "overhead":
            fail(f"filter overhead gave qual {q['qual']}")
        await page.goto(URL)
        await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    await page.select_option("#pDom", "4")
    await page.select_option("#pQual", "cost")
    await page.tap("#goPrac")
    q = await current(page)
    if q["qual"] != "cost" or q["domain"] != 4:
        fail(f"filter domain 4 + cost gave {q['domain']}/{q['qual']}")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()

    # Seed: cost weak (2 right of 5 answers, 40%), overhead strong (6 of 6), secure only 4 answers (hidden).
    cost = [q["id"] for q in BANK if q["qual"] == "cost"][:5]
    ovh = [q["id"] for q in BANK if q["qual"] == "overhead"][:3]
    sec = [q["id"] for q in BANK if q["qual"] == "secure"][:4]
    seed = {q: {"n": 1, "c": 1 if i < 2 else 0, "f": 1 if i < 2 else 0, "r": 0, "d": ""} for i, q in enumerate(cost)}
    seed.update({q: {"n": 2, "c": 2, "f": 1, "r": 0, "d": ""} for q in ovh})
    seed.update({q: {"n": 1, "c": 0, "f": 0, "r": 0, "d": ""} for q in sec})
    ctx, page, errors = await open_app(browser, scheme, {"saa_ver": 2, "saa_q": seed})
    txt = await page.text_content("#quals")
    if "Qualificatori" not in txt or f"40% · 5/{TOT['cost']} viste" not in txt or f"100% · 3/{TOT['overhead']} viste" not in txt:
        fail(f"home qualifier section: {txt!r}")
    if "MOST secure" in txt:
        fail("qualifier with fewer than 5 answers shown")
    labels = await js(page, "[...document.querySelectorAll('#quals .bar .l span:first-child')].map(s=>s.textContent)")
    if labels != ["MOST cost-effective", "LEAST operational overhead"]:
        fail(f"order of qualifiers {labels}")
    btns = await js(page, "[...document.querySelectorAll('#quals [data-qual]')].map(b=>b.dataset.qual)")
    if btns != ["cost"]:
        fail(f"weak-qualifier buttons {btns}")
    else:
        h = await js(page, "document.querySelector('#quals [data-qual]').getBoundingClientRect().height")
        if h < 44:
            fail(f"Pratica su questo qualificatore {h:.0f}px high")
        await page.select_option("#pDom", "1")
        await page.select_option("#pKind", "service")
        await page.tap("#quals [data-qual]")
        q = await current(page)
        if q["qual"] != "cost":
            fail("Pratica su questo qualificatore did not filter by qualifier")
        sel = await js(page, "[document.querySelector('#pDom').value,document.querySelector('#pKind').value,document.querySelector('#pQual').value]")
        if sel != ["0", "", "cost"]:
            fail(f"other filters not reset: {sel}")
    keys = await js(page, "Object.keys(localStorage)")
    if any(k.startswith("saa_qual") for k in keys):
        fail("a new progress key was added")
    if await js(page, "document.documentElement.scrollWidth > 360"):
        fail("horizontal scroll")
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
