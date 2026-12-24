#!/usr/bin/env python3
"""Smoke test on a phone viewport with touch: answers must be registered and graded.

Setup (once):  pip install playwright && python -m playwright install chromium
Run:           python3 -m http.server 8791 --directory public   (in another terminal)
               python3 tests/smoke_test.py
"""
import asyncio
import json
import sys
from pathlib import Path
from playwright.async_api import async_playwright

from mapask import tap_next

URL = "http://localhost:8791/index.html"
BANK = json.loads((Path(__file__).resolve().parent.parent / "public" / "bank.json").read_text(encoding="utf-8"))
LONGEST_REF = max((u for q in BANK for u in q["refs"]), key=len)


NEED_JS = """(() => { const t = document.querySelector('#qMulti');
    return t.classList.contains('hide') ? 1 : (t.textContent.includes('three') ? 3 : 2); })()"""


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
                need = await page.evaluate(NEED_JS)  # 1, 2 or 3 answers (Choose three: spec 024)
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
                links = await page.evaluate("""[...document.querySelectorAll('#exp .src a')].map(a => ({
                    href: a.href, target: a.target, rel: a.rel, h: a.getBoundingClientRect().height}))""")
                if not links:
                    failures.append(f"[{scheme}] q{n}: no 'Fonte' link under the explanation")
                for a in links:
                    own = a["href"] == URL.rsplit("/", 1)[0] + "/credits.txt"  # provenance line (spec 025)
                    if not (a["href"].startswith("https://") or own) or a["target"] != "_blank" or "noopener" not in a["rel"]:
                        failures.append(f"[{scheme}] q{n}: bad source link {a}")
                    if a["h"] < 44:
                        failures.append(f"[{scheme}] q{n}: source link {a['h']:.0f}px high (< 44)")
                await tap_next(page)

            # 360 px: the 'Fonte' row of EVERY question must fit inside the explanation box.
            await page.set_viewport_size({"width": 360, "height": 780})
            need = await page.evaluate(NEED_JS)
            opts = await page.query_selector_all("#opts .opt")
            for idx in range(need):
                await opts[idx].tap()
            await page.tap("#check")  # the explanation box must be visible, or widths are all 0
            # Worst case: a link whose text is the longest raw URL in the bank (longer than any label).
            too_wide = await page.evaluate("""(longest) => {
                const row = document.querySelector('#exp .src');
                if (!row || row.clientWidth === 0) return 'Fonte row not visible';
                const a = row.querySelector('a').cloneNode(); a.textContent = longest; row.appendChild(a);
                const box = document.querySelector('#exp');
                const res = (row.scrollWidth > row.clientWidth + 1 || box.scrollWidth > box.clientWidth + 1)
                    ? `overflow: row ${row.scrollWidth}/${row.clientWidth}, box ${box.scrollWidth}/${box.clientWidth}` : '';
                a.remove();
                return res;
            }""", LONGEST_REF)
            if too_wide:
                failures.append(f"[{scheme}] 360px: {too_wide}")
            if await page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth"):
                failures.append(f"[{scheme}] 360px: horizontal page scroll")
            failures += [f"[{scheme}] page error: {e}" for e in errors]
            await ctx.close()
        await browser.close()
    for f in failures:
        print("FAIL", f)
    print("OK" if not failures else f"{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
