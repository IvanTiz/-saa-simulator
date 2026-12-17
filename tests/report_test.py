#!/usr/bin/env python3
""""Segnala domanda" test (specs/030-report-question) on a 360 px phone, light and dark theme.

Checks: the link is hidden before the answer is checked; after "Verifica" it is shown under the
explanation of two questions; it opens a new tab on the
repository's "new issue" page with the question id in the title and only public data of the question
in the body (no localStorage values); touch target >= 44 px; no horizontal scroll at 360 px.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/report_test.py
"""
import asyncio
import json
import sys
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = "http://localhost:8791/index.html"
BANK = json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))
BY_TEXT = {q["question"]: q for q in BANK}
ISSUES = "https://github.com/IvanTiz/-saa-simulator/issues/new"
SECRET = "ghp_test_token_should_never_leak"


async def js(page, expr):
    return await page.evaluate(expr)


async def run(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True,
                                    color_scheme=scheme)
    await ctx.add_init_script(
        "if(!sessionStorage.getItem('seeded')){sessionStorage.setItem('seeded','1');"
        f"localStorage.setItem('saa_sync',{json.dumps(json.dumps({'token': SECRET, 'gist': 'abc'}))});"
        "localStorage.setItem('saa_date','\"2026-12-30\"')}")
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    await page.wait_for_function("!document.querySelector('#tabGl').classList.contains('hide')")
    await page.select_option("#pTop", "wa")
    await page.select_option("#pN", "999")
    await page.tap("#goPrac")
    await page.wait_for_selector("#exam:not(.hide)")
    if await js(page, "!!document.querySelector('#exp:not(.hide) [data-report]')"):
        fail("report link shown before the answer is checked")
    for n in range(2):
        q = BY_TEXT[await page.text_content("#qText")]
        for k in q["answers"]:
            await page.tap(f"#opts .opt[data-k='{k}']")
        await page.tap("#check")
        a = await page.query_selector(f"#exp [data-report='{q['id']}']")
        if not a:
            fail(f"{q['id']}: report link missing")
        else:
            href = await a.get_attribute("href")
            u = urlparse(href)
            p = parse_qs(u.query)
            if f"{u.scheme}://{u.netloc}{u.path}" != ISSUES:
                fail(f"{q['id']}: link goes to {href[:80]}")
            if p.get("title", [""])[0] != f"[{q['id']}] Segnalazione domanda":
                fail(f"{q['id']}: title {p.get('title')}")
            body = p.get("body", [""])[0]
            if q["id"] not in body or not all(q["options"][k] in body for k in q["answers"]):
                fail(f"{q['id']}: body without id or correct answer")
            if SECRET in href or "2026-12-30" in href:
                fail(f"{q['id']}: personal data in the link")
            if await a.get_attribute("target") != "_blank" or "noopener" not in (await a.get_attribute("rel") or ""):
                fail(f"{q['id']}: link must open a new tab with rel=noopener")
            h = await js(page, f"document.querySelector(\"#exp [data-report='{q['id']}']\").getBoundingClientRect().height")
            if h < 44:
                fail(f"{q['id']}: touch target {h}px")
        if await js(page, "document.documentElement.scrollWidth > 361"):
            fail("horizontal scroll")
        await page.tap("#next")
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
