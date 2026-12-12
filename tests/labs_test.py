#!/usr/bin/env python3
"""Interactive labs test (specs/025-mit-repo-import, research R8) on a 360 px phone, light and dark theme.

Checks: "Laboratori" in the atlas jump bar and a section with the 9 labs; every lab opens in the links
sheet, computes the first case of tests/lab_cases.json through its form and shows numbered steps,
the AWS sources and the provenance link; the "Laboratorio: …" button in a linked topic card;
"Pratica su questo argomento" closes the sheet and starts the practice; labs cannot be opened during a
sprint; 44 px targets; no horizontal scroll.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/labs_test.py
"""
import asyncio
import json
import sys
from pathlib import Path
from playwright.async_api import async_playwright

URL = "http://localhost:8791/index.html"
ROOT = Path(__file__).resolve().parent.parent
CASES = json.loads((ROOT / "tests" / "lab_cases.json").read_text(encoding="utf-8"))
BANK = {q["question"]: q for q in json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))}
IDS = ["iam", "sgnacl", "cidr", "dr", "alarm", "buy", "transfer", "athena", "kinesis"]


async def js(page, expr):
    return await page.evaluate(expr)


async def run(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True, color_scheme=scheme)
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    await page.tap('#tabs button[data-v="atlas"]')
    if not await js(page, "!!document.querySelector('#jump [data-j=\"labs\"]')"):
        fail("no Laboratori entry in the jump bar")
    found = await js(page, "[...document.querySelectorAll('#t-labs [data-lab]')].map(b=>b.dataset.lab)")
    if found != IDS:
        fail(f"labs section {found}")

    for lab in IDS:
        case = next(c for c in CASES if c["lab"] == lab)
        await page.locator(f"#t-labs [data-lab='{lab}']").tap()
        if await js(page, "document.querySelector('#sheet').classList.contains('hide')"):
            fail(f"{lab}: sheet did not open")
            continue
        for k, v in case["input"].items():
            sel = f"#shB [data-k='{k}']"
            if await js(page, f"document.querySelector(\"{sel}\").tagName") == "SELECT":
                await page.select_option(sel, v)
            else:
                await page.fill(sel, str(v))
        small = await js(page, "[...document.querySelectorAll('#shB select,#shB input,#shB button,#shB .labsrc a')].filter(e=>e.getBoundingClientRect().height<44).length")
        if small:
            fail(f"{lab}: {small} targets under 44 px")
        await page.tap("#shB [data-labrun]")
        res = await page.text_content("#shB .labres")
        if res != f"Risultato: {case['expect']['result']}":
            fail(f"{lab}: result {res!r}, expected {case['expect']['result']!r}")
        if await js(page, "document.querySelectorAll('#shB .labsteps li').length") < 1:
            fail(f"{lab}: no steps")
        links = await js(page, "[...document.querySelectorAll('#shB .labsrc a')].map(a=>a.getAttribute('href'))")
        if not any(u.startswith("https://") for u in links) or "credits.txt" not in links:
            fail(f"{lab}: sources or provenance missing {links}")
        if await js(page, "document.documentElement.scrollWidth > 360 || document.querySelector('#shB').scrollWidth > document.querySelector('#shB').clientWidth + 1"):
            fail(f"{lab}: horizontal scroll")
        await page.tap("#shX")

    # Topic card button and practice from the lab.
    if not await js(page, "!!document.querySelector('#t-iam [data-lab=\"iam\"]')"):
        fail("no 'Laboratorio' button in the IAM topic card")
    else:
        await page.locator("#t-iam [data-lab='iam']").tap()
        await page.tap("#shB [data-top]")
        if not await js(page, "document.querySelector('#sheet').classList.contains('hide')"):
            fail("Pratica su questo argomento left the sheet open")
        q = BANK.get(await page.text_content("#qText"))
        if not q or q["topic"] != "iam":
            fail("Pratica su questo argomento did not start an IAM practice")
        await page.tap("#quit")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()

    # Not reachable during a sprint.
    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True, color_scheme=scheme)
    page = await ctx.new_page()
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    await page.tap("#goSprint")
    await js(page, "document.querySelector('[data-lab]')?.click()")
    if not await js(page, "document.querySelector('#sheet').classList.contains('hide')"):
        fail("a lab opened during a sprint")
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
