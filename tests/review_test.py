#!/usr/bin/env python3
"""Regression test for the fixes of the code review of 2026-12-22, on a 360 px phone.

Checks: a saved final exam resumes on browsers without Object.hasOwn; a date typed but not saved survives the
other date's save and a tick; without learn.json a domain is not completed; the old checklist tick w2.weak
does not tick the new item; empty practice filters show a message; the domain check uses 75% on the result
page; the app starts with an old index.html (no new elements) and without final.js.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/review_test.py
"""
import asyncio
import datetime as dt
import json
import re
import sys
from pathlib import Path
from playwright.async_api import async_playwright

URL = "http://localhost:8791/index.html"
ROOT = Path(__file__).resolve().parent.parent / "public"
BANK = json.loads((ROOT / "bank.json").read_text(encoding="utf-8"))
TOPICS = json.loads((ROOT / "topics.json").read_text(encoding="utf-8"))
BY_ID = {q["id"]: q for q in BANK}


def iso(days):
    return (dt.date.today() + dt.timedelta(days=days)).isoformat()


async def main():
    failures = []

    def check(ok, msg):
        if not ok:
            failures.append(msg)

    async with async_playwright() as p:
        browser = await p.chromium.launch()

        async def open_app(seed=None, init="", routes=()):
            # Service workers are blocked so that the routes below really decide what the page receives.
            ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True,
                                            service_workers="block")
            page = await ctx.new_page()
            page.errors = []
            page.on("pageerror", lambda e: page.errors.append(str(e)))
            sets = "".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(json.dumps(v))});" for k, v in (seed or {}).items())
            await ctx.add_init_script(init + "if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');" + sets + "}")
            for url, handler in routes:
                await page.route(url, handler)
            await page.goto(URL)
            await page.wait_for_function("!document.querySelector('#goPrac').disabled", timeout=15000)
            return ctx, page

        async def abort(route):
            await route.abort()

        end = int((dt.datetime.now().timestamp() + 3600) * 1000)
        saved = {"v": 1, "end": end, "cur": 0, "k": "final", "dur": 7800000,
                 "items": [{"id": q["id"], "o": list(range(len(q["options"]))), "sel": [], "f": False, "ms": 0, "s": "u"} for q in BANK[:3]]}

        # 1. No Object.hasOwn (iOS < 15.4): the saved final exam is offered and resumes.
        ctx, page = await open_app({"saa_ver": 2, "saa_exam": saved}, "delete Object.hasOwn;")
        check(await page.is_visible("#resGo"), "no Object.hasOwn: resume card missing")
        await page.tap("#resGo")
        check(await page.is_visible("#exam"), "no Object.hasOwn: exam not resumed")
        check(not page.errors, f"no Object.hasOwn: {page.errors}")
        await ctx.close()

        # 2. Unsaved dates survive: a tick, then the save of the other date.
        ctx, page = await open_app({"saa_ver": 2})
        await page.wait_for_function("/riletti \\(\\d/.test(document.querySelector('#rdD1').textContent)")
        await page.fill("#rdDate", iso(40))
        await page.fill("#rdEndDate", iso(20))
        await page.locator("#rdD1 [data-pk]").first.tap()
        check(await page.input_value("#rdDate") == iso(40) and await page.input_value("#rdEndDate") == iso(20), "tick: typed dates lost")
        # A stage opened in the same task as a re-render stays open (the toggle event comes later).
        await page.evaluate("document.querySelector('#rdD4').open=true;document.querySelector('#rdD1 [data-pk]').click()")
        check(await page.evaluate("document.querySelector('#rdD4').open"), "stage closed by a re-render")
        await page.tap("#rdEndSave")
        check(await page.input_value("#rdDate") == iso(40), "end date saved: typed exam date lost")
        await page.tap("#rdSave")
        check(await page.evaluate("JSON.parse(localStorage.saa_date)") == iso(40), "exam date not saved")
        await ctx.close()

        # 3. learn.json missing: everything done in domain 1 except the patterns → not completed.
        done = {f"{a}:{t}": True for a in "sl" for t in TOPICS}
        qs = {q["id"]: {"n": 1, "c": 1, "f": 1, "r": 0, "d": ""} for q in BANK if q["domain"] == 1}
        seed = {"saa_ver": 2, "saa_q": qs, "saa_path": {"end": iso(20), "start": iso(0), "done": done, "v": {"1": 90}}}
        ctx, page = await open_app(seed, routes=[("**/learn.json", abort)])
        check("Completato" not in await page.text_content("#rdD1 .pst"), "no learn.json: domain 1 shown as completed")
        check("non ancora caricati" in await page.text_content("#rdD1"), "no learn.json: pattern step missing")
        await page.tap("#rdGo")
        check("non sono ancora caricati" in await page.text_content("#shB"), "no learn.json: Continua gives no message")
        await ctx.close()
        seed["saa_path"]["done"]["p:1"] = True
        ctx, page = await open_app(seed)
        check("Completato" in await page.text_content("#rdD1 .pst"), "domain 1 with every step done is not completed")
        await ctx.close()

        # 4. The old tick w2.weak does not tick the new item.
        ctx, page = await open_app({"saa_ver": 2, "saa_date": iso(10), "saa_check": {"w2.weak": True}})
        check(await page.get_attribute('[data-ck="w2.path"]', "aria-checked") == "false", "w2.path already ticked")
        await ctx.close()

        # 5. Filters without questions: message, cleared when a filter changes.
        pair = next((t, u) for t in TOPICS for u in ("secure", "cost") if not any(q["topic"] == t and q["qual"] == u for q in BANK))
        ctx, page = await open_app({"saa_ver": 2})
        await page.select_option("#pTop", pair[0])
        await page.select_option("#pQual", pair[1])
        await page.tap("#goPrac")
        check(await page.is_visible("#pMsg") and "Nessuna domanda" in await page.text_content("#pMsg"), "empty filters: no message")
        await page.select_option("#pQual", "")
        check(not await page.is_visible("#pMsg"), "message still there after changing a filter")
        await page.tap("#goPrac")
        check(await page.is_visible("#exam"), "practice does not start")
        await ctx.close()

        # 6. Domain check: 22/30 (73%) fails, 23/30 (77%) passes, on the result page too.
        ids = [q["id"] for q in BANK if q["domain"] == 1][:30]
        for right, text in ((22, "Non ancora (soglia 75%)"), (23, "Verifica superata")):
            items = []
            for n, i in enumerate(ids):
                q = BY_ID[i]
                wrong = [k for k in range(len(q["options"])) if k not in q["answers"]][:len(q["answers"])]
                items.append({"id": i, "o": list(range(len(q["options"]))), "sel": q["answers"] if n < right else wrong, "f": False, "ms": 0})
            ctx, page = await open_app({"saa_ver": 2, "saa_exam": {"v": 1, "end": end, "cur": 0, "k": "dom", "dur": 3600000, "items": items}})
            await page.tap("#resGo")
            await page.tap("#finish")
            await page.tap("#rvSubmit")
            await page.tap("#rvYes")
            check(await page.text_content("#vd") == text, f"{right}/30: {await page.text_content('#vd')!r}")
            await ctx.close()

        # 7. Mixed files after an update: old index.html, no final.js. The app starts and keeps a saved final exam.
        async def old_html(route):
            html = (ROOT / "index.html").read_text(encoding="utf-8")
            for i in ("goFinal", "pQual", "quals", "srcs", "pMsg"):
                html, n = re.subn(rf'<(\w+)[^>]*\bid="{i}"[^>]*>.*?</\1>', "", html, flags=re.S)
                check(n == 1, f"old html: #{i} not removed")
            await route.fulfill(body=html, content_type="text/html; charset=utf-8")
        ctx, page = await open_app({"saa_ver": 2, "saa_exam": saved}, routes=[("**/index.html", old_html), ("**/final.js", abort)])
        check(await page.is_visible("#resGo"), "mixed files: saved final exam lost")
        check(not page.errors, f"mixed files: {page.errors}")
        await page.tap("#goPrac")
        check(await page.is_visible("#exam"), "mixed files: practice does not start")
        await ctx.close()
        ctx, page = await open_app({"saa_ver": 2}, routes=[("**/final.js", abort)])
        check(await page.is_disabled("#goFinal") and await page.is_enabled("#goExam"), "no final.js: wrong button state")
        check(not page.errors, f"no final.js: {page.errors}")
        await ctx.close()
        await browser.close()

    for f in failures:
        print("FAIL", f)
    print("FAILED" if failures else "OK")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
