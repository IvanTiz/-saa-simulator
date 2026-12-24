#!/usr/bin/env python3
"""Final-week exam test (specs/028-final-week-exam, quickstart.md scenarios 2-7) on a phone viewport.

Checks: start from the home with seeded progress (65 questions, 20/17/15/13, timer 130:00, no source shown,
no glossary); sources saved in saa_exam and kept after a reload and resume; one exam or sprint at a time;
hand-in with the result by source, history "Finale", review list per spec 018 and an export without new keys;
highlight and plan item 5 days before the exam, none at 20 days or without a date; 360 px in both themes.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/final_test.py
"""
import asyncio
import json
import sys
from datetime import date, timedelta
from playwright.async_api import async_playwright

URL = "http://localhost:8791/index.html"
MIX = {1: 20, 2: 17, 3: 15, 4: 13}


async def js(page, expr):
    return await page.evaluate(expr)


async def visible(page, sel):
    return await js(page, f"(() => {{const e = document.querySelector('{sel}'); return !!e && !e.closest('.hide') && e.getClientRects().length > 0}})()")


async def ready(page):
    await page.wait_for_function("!document.querySelector('#goFinal').disabled")


async def seed(page, bank, extra=None):
    """32 questions in the review list, 8 per domain (2 answers, 1 right), and one topic at 50% on 20 answers."""
    wrong = [q["id"] for d in (1, 2, 3, 4) for q in [x for x in bank if x["domain"] == d][:8]]
    qs = {i: {"n": 2, "c": 1, "f": 0, "r": 0, "d": ""} for i in wrong}
    topic = bank[100]["topic"]
    data = {"saa_ver": 2, "saa_wrong": wrong, "saa_q": qs, "saa_topic": {topic: {"c": 10, "n": 20}}, "saa_hist": []}
    data.update(extra or {})
    await js(page, f"(() => {{localStorage.clear(); const d = {json.dumps(data)}; for (const k in d) localStorage.setItem(k, JSON.stringify(d[k]))}})()")
    await page.reload()
    await ready(page)
    return set(wrong)


async def run(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    ctx = await browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True,
                                    color_scheme=scheme, accept_downloads=True)
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    await page.goto(URL)
    await ready(page)
    bank = await js(page, "fetch('bank.json').then(r => r.json())")
    by = {q["id"]: q for q in bank}
    wrong = await seed(page, bank)

    # Scenario 2: start, 65 questions, timer 130:00, no source and no glossary during the exam.
    await page.tap("#goFinal")
    await page.wait_for_selector("#exam:not(.hide)")
    t = (await page.text_content("#timer")).strip()
    if t not in ("130:00", "129:59"):
        fail(f"timer starts at {t}")
    if "finale" not in await page.text_content("#sub"):
        fail("subtitle without 'esame finale'")
    body = await page.text_content("#exam")
    if any(s in body for s in ("Ripasso ", "Punti deboli", "Mai viste")):
        fail("source visible during the exam")
    if await visible(page, "#tbGl"):
        fail("glossary available during the final exam")
    await page.tap("#opts .opt")
    await page.tap("#next")
    x = await js(page, "JSON.parse(localStorage.getItem('saa_exam'))")
    items = x["items"]
    if x["k"] != "final" or len(items) != 65 or len({i["id"] for i in items}) != 65:
        fail(f"saa_exam k={x['k']} items={len(items)}")
    for d, m in MIX.items():
        n = sum(1 for i in items if by[i["id"]]["domain"] == d)
        if n != m:
            fail(f"domain {d}: {n} != {m}")
    if not all(i.get("s") in ("r", "w", "u", "o") for i in items):
        fail("an item without a source")
    nr = sum(1 for i in items if i["s"] == "r")
    if nr < 23 or not all(i["id"] in wrong for i in items if i["s"] == "r"):
        fail(f"review items {nr}")
    srcs = {i["id"]: i["s"] for i in items}

    # Scenario 3: reload, resume card, same question and sources.
    await page.reload()
    await ready(page)
    if "Esame finale in corso" not in (await page.text_content("#resume") or ""):
        fail("no 'Esame finale in corso' card after a reload")
    await page.tap("#resGo")
    await page.wait_for_selector("#exam:not(.hide)")
    y = await js(page, "JSON.parse(localStorage.getItem('saa_exam'))")
    if y["cur"] != 1 or {i["id"]: i["s"] for i in y["items"]} != srcs or y["k"] != "final":
        fail("resume lost the position or the sources")

    # Scenario 5: answer review items right, the others wrong, then hand in.
    sx = await js(page, "JSON.parse(localStorage.getItem('saa_exam'))")
    for i in sx["items"]:
        q = by[i["id"]]
        i["sel"] = q["answers"] if i["s"] == "r" else [k for k in range(len(q["options"])) if k not in q["answers"]][:len(q["answers"])]
        i["f"] = False
    await js(page, f"localStorage.setItem('saa_exam', JSON.stringify({json.dumps(sx)}))")
    await page.reload()
    await ready(page)
    await page.tap("#resGo")
    await page.wait_for_selector("#exam:not(.hide)")
    await page.tap("#finish")
    await page.tap("#rvSubmit")
    await page.tap("#rvYes")
    await page.wait_for_selector("#res:not(.hide)")
    rows = await js(page, "[...document.querySelectorAll('#srcs .bar .l')].map(e => [e.children[0].textContent, e.children[1].textContent])")
    total = sum(int(v.split("/")[1].split(" ")[0]) for _, v in rows)
    rev = [v for k, v in rows if k == "Ripasso"]
    if total != 65 or not rev or rev[0].split(" ")[0] != f"{nr}/{nr}":
        fail(f"result by source {rows}")
    h = await js(page, "JSON.parse(localStorage.getItem('saa_hist'))")
    if not h or h[0]["m"] != "Finale" or h[0]["n"] != 65:
        fail(f"history {h[:1]}")
    w2 = set(await js(page, "JSON.parse(localStorage.getItem('saa_wrong'))"))
    q2 = await js(page, "JSON.parse(localStorage.getItem('saa_q'))")
    others = [i for i, s in srcs.items() if s != "r"]
    if not all(i in w2 for i in others):
        fail("wrong answers did not enter the review list")
    if not all(q2[i]["r"] == 1 for i, s in srcs.items() if s == "r"):
        fail("right sure answers did not count for the review list (spec 018)")
    # FR-014 / SC-005: the export has the same keys as before and no exam in progress.
    await page.tap("#home2")
    async with page.expect_download() as dl:
        await page.tap("#expBtn")
    exp = json.loads(open(await (await dl.value).path(), encoding="utf-8").read())
    # The final exam adds no key; saa_path is the domain path of spec 032, saa_note the schema of spec 039.
    if set(exp["data"]) != {"saa_ver", "saa_wrong", "saa_topic", "saa_hist", "saa_q", "saa_date", "saa_check", "saa_path", "saa_note"} or exp["format"] != 1:
        fail(f"export keys changed: {sorted(exp['data'])}")
    if "Finale" not in await page.text_content("#hist"):
        fail("history table without 'Finale'")
    if "1/3" not in await page.text_content("#rdChecks"):
        fail("the final exam does not count among the exams of the readiness panel")

    # Scenario 4: with a sprint in progress, the final exam asks to resume it.
    await page.tap("#goSprint")
    await page.wait_for_selector("#exam:not(.hide)")
    await page.reload()
    await ready(page)
    await page.tap("#goFinal")
    if await visible(page, "#exam") or not (await page.text_content("#resMsg")).strip():
        fail("final exam started with a sprint in progress")
    await js(page, "localStorage.removeItem('saa_exam')")

    # Scenario 6: highlight and plan item 5 days before; none at 20 days and without a date.
    for days, on in ((5, True), (1, True), (20, False), (None, False)):
        extra = {"saa_date": (date.today() + timedelta(days=days)).isoformat() if days is not None else ""}
        await seed(page, bank, extra)
        pri = await js(page, "document.querySelector('#goFinal').classList.contains('pri')")
        epri = await js(page, "document.querySelector('#goExam').classList.contains('pri')")
        item = await js(page, "!!document.querySelector('#rdExam [data-act=\"final\"]')")
        if (pri, item, epri) != (on, on, not on):
            fail(f"date {days}: goFinal.pri={pri} plan item={item} goExam.pri={epri}")
        if on:
            await js(page, "document.querySelector('#rdFinal').open=true")
            await page.tap("#rdExam [data-act=\"final\"]")
            await page.wait_for_selector("#exam:not(.hide)")
            if (await js(page, "JSON.parse(localStorage.getItem('saa_exam')).k")) != "final":
                fail("plan item does not start the final exam")
            await js(page, "localStorage.removeItem('saa_exam')")
            await page.goto(URL)
            await ready(page)

    # Domain card: ticked automatically when >= 80% of the domain is seen with >= 75% right.
    d4 = [q["id"] for q in bank if q["domain"] == 4]
    qs = {i: {"n": 4, "c": 4 if k % 5 else 2, "f": 0, "r": 0, "d": ""} for k, i in enumerate(d4)}
    await seed(page, bank, {"saa_q": qs, "saa_wrong": [], "saa_topic": {}})
    # Spec 032: the domain card became the "Domande" step of each domain stage.
    ticks = await js(page, "[1,2,3,4].map(d=>document.querySelector(`#rdD${d} [data-act='dom:${d}']`).closest('li').classList.contains('y'))")
    if ticks != [False, False, False, True]:
        fail(f"domain question steps {ticks}")
    await js(page, "document.querySelector('#rdD4').open=true")
    await page.tap("#rdD4 [data-act='dom:4']")
    await page.wait_for_selector("#exam:not(.hide)")
    ids = await js(page, "[...new Set([...document.querySelectorAll('#grid button')].map(b=>b.dataset.i))].length")
    if ids < 1:
        fail("domain card did not start a practice")
    await page.goto(URL)
    await ready(page)

    if errors:
        fail(f"page errors: {errors}")
    await ctx.close()


async def narrow(browser, scheme, failures):
    """Scenario 7: 360 px, no horizontal scroll, button >= 44 px, also on the result page."""
    ctx = await browser.new_context(viewport={"width": 360, "height": 740}, has_touch=True, is_mobile=True, color_scheme=scheme)
    page = await ctx.new_page()
    await page.goto(URL)
    await ready(page)
    over = "document.documentElement.scrollWidth > document.documentElement.clientWidth"
    h = await js(page, "document.querySelector('#goFinal').getBoundingClientRect().height")
    if h < 44:
        failures.append(f"[{scheme} 360] goFinal {h}px high")
    if await js(page, over):
        failures.append(f"[{scheme} 360] horizontal scroll on the home")
    await page.tap("#goFinal")
    await page.wait_for_selector("#exam:not(.hide)")
    await page.tap("#finish")
    await page.tap("#rvSubmit")
    await page.tap("#rvYes")
    await page.wait_for_selector("#res:not(.hide)")
    if not await visible(page, "#srcs .bar"):
        failures.append(f"[{scheme} 360] no result by source")
    if await js(page, over):
        failures.append(f"[{scheme} 360] horizontal scroll on the result")
    await ctx.close()


async def main():
    failures = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for scheme in ("light", "dark"):
            await run(browser, scheme, failures)
            await narrow(browser, scheme, failures)
        await browser.close()
    if failures:
        print("FAIL\n" + "\n".join(failures))
        sys.exit(1)
    print("OK final_test: start, quotas, resume, one exam at a time, result by source, history, export, highlight, 360 px")


if __name__ == "__main__":
    asyncio.run(main())
