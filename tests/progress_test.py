#!/usr/bin/env python3
"""Progress export/import test (docs/specs/009-progress-export.md).

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/progress_test.py
"""
import asyncio
import json
import re
import sys
from pathlib import Path
from playwright.async_api import async_playwright

URL = "http://localhost:8791/index.html"
BANK = json.loads((Path(__file__).resolve().parent.parent / "public" / "bank.json").read_text(encoding="utf-8"))
IDS = [q["id"] for q in BANK]
KEYS = ("saa_ver", "saa_wrong", "saa_topic", "saa_hist", "saa_q", "saa_date", "saa_check", "saa_path", "saa_note")

SAMPLE = {
    "saa_ver": 2,
    "saa_wrong": [IDS[3], IDS[10], IDS[42], "q-9999"],  # q-9999: unknown id, kept but not counted
    "saa_topic": {BANK[0]["topic"]: {"c": 7, "n": 12}, "old-topic": {"c": 1, "n": 3}},
    "saa_hist": [{"t": "05/12 21:10", "m": "Esame", "c": 50, "n": 65, "s": 792, "u": [30, 41]},
                 {"t": "04/12 08:02", "m": "Pratica", "c": 15, "n": 20, "s": 775}],
    # spec 018: per-question state (answers, right, first right, review progress, day)
    "saa_q": {IDS[3]: {"n": 2, "c": 1, "f": 0, "r": 1, "d": "2026-12-07"}, IDS[5]: {"n": 1, "c": 1, "f": 1, "r": 0, "d": ""}},
    "saa_date": "2026-12-29",  # spec 020: exam date
    "saa_check": {"w2.book": True, "w1.exams": True},  # spec 025: pre-exam checklist
    # spec 032: domain path (end date, ticks, last domain checks)
    "saa_path": {"end": "2026-12-22", "start": "2026-12-01", "done": {"s:iam": True, "p:1": True}, "v": {"1": 80}},
    "saa_note": {"q-0004": {"t": "NLB → L4\n    └── IP statici", "d": "2026-12-05", "s": 1, "b": "ELB"}, "u-abc1": {"t": "Regola mia", "d": "2026-12-05", "s": 1, "p": "s3"}},
}
OTHER = {"saa_ver": 2, "saa_wrong": [IDS[0]], "saa_topic": {}, "saa_hist": [], "saa_q": {}, "saa_date": "", "saa_check": {}, "saa_path": {"end": "", "start": "", "done": {}, "v": {}}, "saa_note": {}}
# A file exported before spec 018 has no saa_q (nor saa_date, spec 020): it is still accepted, they become empty.
LEGACY = {k: v for k, v in SAMPLE.items() if k not in ("saa_q", "saa_date", "saa_check", "saa_path", "saa_note")}


def wrap(data, **over):
    return {"app": "saa-c03-simulator", "format": 1, "exported": "2026-12-06T09:30:00.000Z", "data": data, **over}


async def new_page(browser, seed, errors):
    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True,
                                    accept_downloads=True)
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    if seed is not None:
        await ctx.add_init_script(
            "if(!sessionStorage.getItem('seeded')){sessionStorage.setItem('seeded','1');"
            + "".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(json.dumps(v))});" for k, v in seed.items())
            + "}")
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#impBtn').disabled")
    return ctx, page


async def stored(page):
    return await page.evaluate(f"Object.fromEntries({list(KEYS)}.map(k=>[k,JSON.parse(localStorage.getItem(k))]))")


async def main() -> int:
    failures = []
    errors = []
    tmp = Path(__file__).resolve().parent / ".progress_tmp"
    tmp.mkdir(exist_ok=True)
    try:
        await run(failures, errors, tmp)
    finally:
        for f in tmp.iterdir():
            f.unlink()
        tmp.rmdir()
    failures += [f"pageerror: {e}" for e in errors]
    for f in failures:
        print("FAIL", f)
    print("OK" if not failures else f"{len(failures)} failure(s)")
    return 1 if failures else 0


async def run(failures, errors, tmp) -> None:
    async with async_playwright() as p:
        browser = await p.chromium.launch()

        # 1. Export from a browser with progress.
        ctx, page = await new_page(browser, SAMPLE, errors)
        async with page.expect_download() as dl:
            await page.tap("#expBtn")
        download = await dl.value
        if not re.fullmatch(r"saa-progressi-\d{4}-\d{2}-\d{2}\.json", download.suggested_filename):
            failures.append(f"export: bad file name {download.suggested_filename}")
        exported = tmp / "export.json"
        await download.save_as(exported)
        doc = json.loads(exported.read_text(encoding="utf-8"))
        if doc.get("app") != "saa-c03-simulator" or doc.get("format") != 1 or "exported" not in doc:
            failures.append(f"export: bad header {[k for k in doc if k != 'data']}")
        if doc.get("data") != SAMPLE:
            failures.append(f"export: data differs from localStorage: {doc.get('data')}")
        if "progressi-" not in await page.text_content("#progMsg"):
            failures.append("export: no confirmation message")
        # Layout on a 360 px phone: touch targets and no horizontal scroll.
        for sel in ("#expBtn", "#impBtn"):
            h = await page.evaluate(f"document.querySelector('{sel}').getBoundingClientRect().height")
            if h < 44:
                failures.append(f"{sel}: {h:.0f}px high (< 44)")
        if await page.evaluate("document.documentElement.scrollWidth > window.innerWidth"):
            failures.append("horizontal scroll at 360 px")
        await ctx.close()

        # 2. Import into a clean browser: cancel first, then confirm.
        ctx, page = await new_page(browser, None, errors)
        before = await stored(page)
        await page.set_input_files("#impFile", str(exported))
        await page.wait_for_selector("#impConf:not(.hide) #iYes")
        conf = await page.text_content("#impConf")
        if "3 errori" not in conf or "2 tentativi" not in conf:
            failures.append(f"import: confirmation text wrong: {conf!r}")
        await page.tap("#iNo")
        if await stored(page) != before:
            failures.append("import: Annulla changed localStorage")
        await page.set_input_files("#impFile", str(exported))
        await page.wait_for_selector("#impConf:not(.hide) #iYes")
        await page.tap("#iYes")
        if await stored(page) != SAMPLE:
            failures.append(f"import: localStorage not restored: {await stored(page)}")
        if await page.text_content("#wrongN") != "3":
            failures.append(f"import: home shows {await page.text_content('#wrongN')} errors, expected 3")
        if "792" not in await page.text_content("#hist"):
            failures.append("import: history not shown on home")
        if "importati" not in await page.text_content("#progMsg"):
            failures.append("import: no success message")
        await page.reload()
        await page.wait_for_function("!document.querySelector('#impBtn').disabled")
        if await stored(page) != SAMPLE:
            failures.append("import: data lost after reload")
        await ctx.close()

        # 2b. A file exported before spec 018 (no saa_q) imports and clears saa_q.
        legacy = tmp / "legacy.json"
        legacy.write_text(json.dumps(wrap(LEGACY)), encoding="utf-8")
        ctx, page = await new_page(browser, SAMPLE, errors)
        await page.set_input_files("#impFile", str(legacy))
        await page.wait_for_selector("#impConf:not(.hide) #iYes")
        await page.tap("#iYes")
        if await stored(page) != {**LEGACY, "saa_q": {}, "saa_date": "", "saa_check": {}, "saa_path": {"end": "", "start": "", "done": {}, "v": {}},
                                       "saa_note": {i: {"t": "", "d": "", "s": 0} for i in LEGACY["saa_wrong"]}}:
            failures.append(f"legacy import: unexpected localStorage {await stored(page)}")
        await ctx.close()

        # 2c. A file exported while flashcards existed (saa_cards) still imports; the field is ignored.
        old = tmp / "with-cards.json"
        old.write_text(json.dumps(wrap({**SAMPLE, "saa_cards": {"c-001": 0, "c-002": 3}})), encoding="utf-8")
        ctx, page = await new_page(browser, OTHER, errors)
        await page.set_input_files("#impFile", str(old))
        await page.wait_for_selector("#impConf:not(.hide) #iYes")
        await page.tap("#iYes")
        if await stored(page) != SAMPLE or await page.evaluate("localStorage.getItem('saa_cards')") is not None:
            failures.append("import of a file with saa_cards: unexpected localStorage")
        await ctx.close()

        # 3. Invalid files are rejected and leave the data unchanged.
        bad = {
            "not-json": "{not json",
            "wrong-app": json.dumps(wrap(SAMPLE, app="other-app")),
            "format-2": json.dumps(wrap(SAMPLE, format=2)),
            "ver-1": json.dumps(wrap({**SAMPLE, "saa_ver": 1})),
            "wrong-ints": json.dumps(wrap({**SAMPLE, "saa_wrong": [3, 10]})),
            "c-gt-n": json.dumps(wrap({**SAMPLE, "saa_topic": {"s3": {"c": 5, "n": 2}}})),
            "hist-bad": json.dumps(wrap({**SAMPLE, "saa_hist": [{"t": "x", "m": "Esame", "c": "50", "n": 65, "s": 1}]})),
            "q-bad": json.dumps(wrap({**SAMPLE, "saa_q": {IDS[0]: {"n": 1, "c": 2, "f": 0, "r": 0, "d": ""}}})),
            "date-bad": json.dumps(wrap({**SAMPLE, "saa_date": "29/12/2026"})),
            "check-bad": json.dumps(wrap({**SAMPLE, "saa_check": {"w2.book": "yes"}})),
            "check-key": json.dumps(wrap({**SAMPLE, "saa_check": {"x9.book": True}})),
            "path-key": json.dumps(wrap({**SAMPLE, "saa_path": {"end": "", "start": "", "done": {"x:iam": True}, "v": {}}})),
            "path-date": json.dumps(wrap({**SAMPLE, "saa_path": {"end": "22/12/2026", "start": "", "done": {}, "v": {}}})),
            "path-ver": json.dumps(wrap({**SAMPLE, "saa_path": {"end": "", "start": "", "done": {}, "v": {"5": 80}}})),
            "too-big": json.dumps(wrap(SAMPLE, pad="x" * 1_100_000)),
        }
        ctx, page = await new_page(browser, OTHER, errors)
        for name, body in bad.items():
            f = tmp / f"{name}.json"
            f.write_text(body, encoding="utf-8")
            await page.set_input_files("#impFile", str(f))
            # Either the error message or (wrongly) the confirmation appears.
            await page.wait_for_selector("#progMsg.bad, #impConf:not(.hide)", timeout=5000)
            msg = await page.text_content("#progMsg")
            if "non sono cambiati" not in msg:
                failures.append(f"invalid {name}: unexpected message {msg!r}")
            if not await page.evaluate("document.querySelector('#impConf').classList.contains('hide')"):
                failures.append(f"invalid {name}: confirmation shown")
            if await stored(page) != OTHER:
                failures.append(f"invalid {name}: localStorage changed")
            await page.evaluate("document.querySelector('#progMsg').className='pmsg';"
                                "document.querySelector('#impConf').classList.add('hide')")
        await ctx.close()
        await browser.close()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
