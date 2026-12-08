#!/usr/bin/env python3
"""localStorage migration from bank indexes to stable ids (docs/specs/001-stable-ids.md §5.1).

Setup (once):  pip install playwright && python -m playwright install chromium
Run:           python3 -m http.server 8791 --directory public   (in another terminal)
               python3 tests/migration_test.py
"""
import asyncio
import json
import sys
from playwright.async_api import async_playwright

URL = "http://localhost:8791/index.html"

# name, initial localStorage (raw strings), expected saa_wrong, expected counter on the home page
CASES = [
    ("old format", {"saa_wrong": "[0,5,259]"}, ["q-0001", "q-0006", "q-0260"], 3),
    ("indexes outside the bank", {"saa_wrong": "[0,999,-1]"}, ["q-0001"], 1),
    ("old format with duplicates", {"saa_wrong": "[4,4]"}, ["q-0005"], 1),
    ("already migrated", {"saa_ver": "2", "saa_wrong": '["q-0010"]'}, ["q-0010"], 1),
    ("unknown id", {"saa_ver": "2", "saa_wrong": '["q-9999","q-0002"]'}, ["q-9999", "q-0002"], 1),
    ("empty", {}, [], 0),
    ("corrupted JSON", {"saa_wrong": "not json"}, [], 0),
    ("not an array", {"saa_wrong": '{"a":1}'}, [], 0),
]


async def open_app(browser, storage: dict):
    ctx = await browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    # Runs before the app script, once per context (not on later reloads of the same page).
    await ctx.add_init_script(f"if(!sessionStorage.getItem('seeded')){{sessionStorage.setItem('seeded','1');"
                              f"localStorage.clear();for(const [k,v] of Object.entries({json.dumps(storage)}))"
                              f"localStorage.setItem(k,v)}}")
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    return ctx, page, errors


async def read_state(page):
    return await page.evaluate("""() => ({
        wrong: JSON.parse(localStorage.getItem('saa_wrong') || 'null'),
        ver: localStorage.getItem('saa_ver'),
        counter: +document.querySelector('#wrongN').textContent,
        reviewDisabled: document.querySelector('#goWrong').disabled,
    })""")


async def main() -> int:
    failures = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()

        for name, storage, want_wrong, want_count in CASES:
            ctx, page, errors = await open_app(browser, storage)
            st = await read_state(page)
            if st["wrong"] != want_wrong:
                failures.append(f"{name}: saa_wrong={st['wrong']}, expected {want_wrong}")
            if st["ver"] != "2":
                failures.append(f"{name}: saa_ver={st['ver']}, expected 2")
            if st["counter"] != want_count:
                failures.append(f"{name}: counter={st['counter']}, expected {want_count}")
            if st["reviewDisabled"] != (want_count == 0):
                failures.append(f"{name}: 'Ripassa errori' disabled={st['reviewDisabled']}")
            failures += [f"{name}: page error {e}" for e in errors]
            await ctx.close()

        # The old indexes must point to the same questions as in v1: index 5 -> 6th question of the bank.
        ctx, page, errors = await open_app(browser, {"saa_wrong": "[5]"})
        await page.tap("#goWrong")
        shown = await page.evaluate("document.querySelector('#qText').textContent")
        sixth = await page.evaluate("fetch('bank.json').then(r=>r.json()).then(b=>b[5].question)")
        if shown != sixth:
            failures.append("old index 5: 'Ripassa errori' does not show the 6th question of the bank")
        failures += [f"same question: page error {e}" for e in errors]
        await ctx.close()

        # A wrong answer in practice stores the question id; review offers it; two right answers on different days remove it.
        ctx, page, errors = await open_app(browser, {})
        await page.tap("#goPrac")
        qid, wrong_key, right_keys = await page.evaluate("""async () => {
            const b = await (await fetch('bank.json')).json();
            const q = b.find(x => x.question === document.querySelector('#qText').textContent);
            const wrong = [...Array(q.options.length).keys()].find(k => !q.answers.includes(k));
            return [q.id, wrong, q.answers];
        }""")
        await page.tap(f'#opts .opt[data-k="{wrong_key}"]')
        if len(right_keys) > 1:  # "Choose two": pick a second option so that Verifica is enabled
            other = next(k for k in range(5) if k != wrong_key)
            await page.tap(f'#opts .opt[data-k="{other}"]')
        await page.tap("#check")
        stored = await page.evaluate("JSON.parse(localStorage.getItem('saa_wrong'))")
        if stored != [qid]:
            failures.append(f"wrong answer: saa_wrong={stored}, expected ['{qid}']")
        await page.reload()
        await page.wait_for_function("!document.querySelector('#goPrac').disabled")
        await page.tap("#goWrong")
        for k in right_keys:
            await page.tap(f'#opts .opt[data-k="{k}"]')
        await page.tap("#check")
        # Spaced review (spec 018): the first right answer keeps it in the list, a second one on another day removes it.
        stored = await page.evaluate("JSON.parse(localStorage.getItem('saa_wrong'))")
        if stored != [qid]:
            failures.append(f"first right answer in review: saa_wrong={stored}, expected ['{qid}']")
        await page.evaluate(f"(() => {{const q = JSON.parse(localStorage.getItem('saa_q')); q['{qid}'].d = '2000-01-01';"
                            "localStorage.setItem('saa_q', JSON.stringify(q))})()")
        await page.reload()
        await page.wait_for_function("!document.querySelector('#goPrac').disabled")
        await page.tap("#goWrong")
        for k in right_keys:
            await page.tap(f'#opts .opt[data-k="{k}"]')
        await page.tap("#check")
        stored = await page.evaluate("JSON.parse(localStorage.getItem('saa_wrong'))")
        if stored != []:
            failures.append(f"right answer on another day: saa_wrong={stored}, expected []")
        failures += [f"practice flow: page error {e}" for e in errors]
        await ctx.close()

        await browser.close()
    for f in failures:
        print("FAIL", f)
    print("OK" if not failures else f"{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
