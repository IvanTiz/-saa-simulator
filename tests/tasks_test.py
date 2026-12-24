#!/usr/bin/env python3
"""Exam guide task statements test (specs/026-exam-guide-coverage) on a 360 px phone, light and dark theme.

Checks: the "Task della guida" filter lists the tasks of public/guide.json grouped by domain; choosing a
task aligns the domain and the practice proposes only that task; choosing another domain clears the
task; home section "Task della guida d'esame" from seeded saa_q with the button "Pratica su questo
task" on the weakest task only; the day plan no longer proposes tasks (spec 028); the task buttons are not
reachable during an exam; no new progress keys; 44 px targets; no horizontal scroll.
(guide.json in the offline cache is checked by tests/pwa_test.py.)

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/tasks_test.py
"""
import asyncio
import json
import sys
from datetime import date, timedelta
from pathlib import Path
from playwright.async_api import async_playwright

from mapask import tap_next

URL = "http://localhost:8791/index.html"
ROOT = Path(__file__).resolve().parent.parent
BANK = json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))
GUIDE = json.loads((ROOT / "public" / "guide.json").read_text(encoding="utf-8"))
BY_TEXT = {q["question"]: q for q in BANK}
USED = sorted({q["task"] for q in BANK})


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

    # Filter: options, domain sync, practice on one task.
    ctx, page, errors = await open_app(browser, scheme)
    opts = await js(page, "[...document.querySelectorAll('#pTask option')].map(o=>o.value).filter(Boolean)")
    if opts != USED:
        fail(f"#pTask options {opts}, expected {USED}")
    groups = await js(page, "[...document.querySelectorAll('#pTask optgroup')].map(g=>g.label)")
    if groups != [f"Dominio {d}" for d in (1, 2, 3, 4)]:
        fail(f"#pTask groups {groups}")
    titles = {t["id"]: t["title"] for t in GUIDE["tasks"]}
    label = await js(page, "document.querySelector('#pTask option[value=\"3.5\"]').textContent")
    if label != f"3.5 · {titles['3.5']}":
        fail(f"option label {label!r}")
    h = await js(page, "document.querySelector('#pTask').getBoundingClientRect().height")
    if h < 44:
        fail(f"#pTask {h:.0f}px high")
    await page.select_option("#pTask", "4.4")
    if await js(page, "document.querySelector('#pDom').value") != "4":
        fail("choosing task 4.4 did not set the domain to 4")
    await page.select_option("#pDom", "2")
    if await js(page, "document.querySelector('#pTask').value") != "":
        fail("choosing domain 2 did not clear task 4.4")
    await page.select_option("#pTask", "4.4")
    await page.select_option("#pN", "10")
    await page.tap("#goPrac")
    for _ in range(10):
        q = await current(page)
        if q["task"] != "4.4":
            fail(f"filter 4.4: got {q['id']} ({q['task']})")
        for k in range(len(q["answers"])):  # 1, 2 or 3 answers
            await page.tap(f"#opts .opt >> nth={k}")
        await page.tap("#check")
        if await js(page, "document.querySelector('#next').disabled"):
            break
        await tap_next(page)
    if await js(page, "document.documentElement.scrollWidth > 360"):
        fail("horizontal scroll in practice")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()

    # Home section and day plan from seeded saa_q: 4.4 weak (3/10), 2.2 strong (10/10), 1.1 too few answers.
    weak = [q["id"] for q in BANK if q["task"] == "4.4"][:10]
    strong = [q["id"] for q in BANK if q["task"] == "2.2"][:10]
    few = [q["id"] for q in BANK if q["task"] == "1.1"][:3]
    seed = {q: {"n": 1, "c": 1 if i < 3 else 0, "f": 1 if i < 3 else 0, "r": 0, "d": ""} for i, q in enumerate(weak)}
    seed.update({q: {"n": 1, "c": 1, "f": 1, "r": 0, "d": ""} for q in strong})
    seed.update({q: {"n": 1, "c": 0, "f": 0, "r": 0, "d": ""} for q in few})
    exam_day = (date.today() + timedelta(days=20)).isoformat()
    ctx, page, errors = await open_app(browser, scheme, {"saa_ver": 2, "saa_q": seed, "saa_date": exam_day})
    txt = await page.text_content("#tasks")
    if "Task della guida" not in txt or "4.4 " + titles["4.4"] not in txt or "30% · 10 viste" not in txt or "100% · 10 viste" not in txt:
        fail(f"home tasks section: {txt!r}")
    if "1.1 " in txt:
        fail("task 1.1 shown with fewer than 5 answers")
    btns = await js(page, "[...document.querySelectorAll('#tasks [data-task]')].map(b=>b.dataset.task)")
    if btns != ["4.4"]:
        fail(f"weak-task buttons {btns}")
    plan = await js(page, "[...document.querySelectorAll('#ready [data-act^=\"task:\"]')].map(b=>b.dataset.act)")
    if plan:  # spec 028 (2026-12-16): the day plan no longer proposes topics or tasks
        fail(f"day plan task action {plan}")
    if await js(page, "document.documentElement.scrollWidth > 360"):
        fail("horizontal scroll on home")
    if btns:
        h = await js(page, "document.querySelector('#tasks [data-task]').getBoundingClientRect().height")
        if h < 44:
            fail(f"Pratica su questo task {h:.0f}px high")
        await page.tap("#tasks [data-task]")
        q = await current(page)
        if q["task"] != "4.4" or await js(page, "document.querySelector('#pTask').value") != "4.4":
            fail("Pratica su questo task did not filter by task")
    keys = await js(page, "Object.keys(localStorage)")
    if any(k.startswith("saa_task") for k in keys):
        fail("a new progress key was added")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()

    # During an exam the task buttons are not reachable.
    ctx, page, errors = await open_app(browser, scheme, {"saa_ver": 2, "saa_q": seed, "saa_date": exam_day})
    await page.tap("#goExam")
    visible = await js(page, "[...document.querySelectorAll('[data-task],[data-act^=\"task:\"]')].some(b=>b.offsetParent!==null)")
    if visible:
        fail("task buttons visible during an exam")
    before = await page.text_content("#qText")
    await js(page, "document.querySelector('#tasks [data-task]')?.click()")
    if await page.text_content("#qText") != before:
        fail("a task button changed the exam in progress")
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
