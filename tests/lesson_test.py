#!/usr/bin/env python3
"""Feynman lessons test (docs/specs/023-feynman-lessons.md) on a 360 px phone, light and dark theme.

Checks: in practice, after "Verifica" the mini-lesson shows its 7 sections in order, one row per wrong
option with the letter shown in this session (also for "Choose two"); a question without a mini-lesson
keeps the old explanation; the links sheet (topic, comparison, glossary) opens and closes with one tap
and leaves the question unchanged, "Avanti" stays reachable; nothing of the
lesson before an exam/sprint is handed in, mini-lesson in its review; mini-lesson in "Ripassa errori";
atlas with a lesson in all 22 topics, coverage lines and the comparisons list; learn.json missing →
app as before; learn.json slow → the home is usable before it arrives; 44 px targets; no horizontal scroll.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/lesson_test.py
"""
import asyncio
import json
import sys
from pathlib import Path
from playwright.async_api import async_playwright

from mapask import tap_next

URL = "http://localhost:8791/index.html"
ROOT = Path(__file__).resolve().parent.parent
BANK = json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))
LEARN = json.loads((ROOT / "public" / "learn.json").read_text(encoding="utf-8"))
TOPICS = json.loads((ROOT / "public" / "topics.json").read_text(encoding="utf-8"))
BY_TEXT = {q["question"]: q for q in BANK}
LESSONS = LEARN["questions"]
SECTIONS = ["In parole semplici", "Keyword", "Cosa chiede davvero", "Perché", "Perché non le altre", "Regola d'esame", "Collegamenti"]
L = "ABCDE"


async def js(page, expr):
    return await page.evaluate(expr)


async def open_app(browser, scheme, seed=None, route=None):
    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True,
                                    color_scheme=scheme)
    if route:
        await ctx.route("**/learn.json", route)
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


async def learn_ready(page):
    await page.wait_for_function("!document.querySelector('#tabGl').classList.contains('hide')")


async def current(page):
    return BY_TEXT[await page.text_content("#qText")]


async def shown_order(page, q):
    """Option indexes in the order shown on screen."""
    texts = await js(page, "[...document.querySelectorAll('#opts .opt span:last-child')].map(s=>s.textContent)")
    return [q["options"].index(t) for t in texts]


async def answer(page, q, wrong=True):
    order = await shown_order(page, q)
    need = len(q["answers"])
    picks = [k for k in order if (k not in q["answers"]) == wrong][:need]
    for k in picks:
        await page.tap(f"#opts .opt[data-k='{k}']")
    return order, picks


async def check_lesson(page, q, order, picks, fail):
    heads = await js(page, "[...document.querySelectorAll('#exp .ln > section > h3')].map(h=>h.textContent)")
    if len(heads) != 7 or any(not h.startswith(s) for h, s in zip(heads, SECTIONS)):
        fail(f"{q['id']}: sections {heads}")
    right = " e ".join(sorted(L[order.index(k)] for k in q["answers"]))
    if heads and heads[3] != f"Perché {right}":
        fail(f"{q['id']}: title {heads[3]!r}, expected 'Perché {right}'")
    rows = await js(page, "[...document.querySelectorAll('#exp .ln-no li')].map(li=>({b:li.querySelector('b').textContent,mine:li.classList.contains('mine')}))")
    wrong = [k for k in order if k not in q["answers"]]
    if [r["b"] for r in rows] != [L[order.index(k)] for k in wrong]:
        fail(f"{q['id']}: distractor letters {[r['b'] for r in rows]}, expected {[L[order.index(k)] for k in wrong]}")
    if [r["mine"] for r in rows] != [k in picks for k in wrong]:
        fail(f"{q['id']}: the user's answer is not marked in the distractor rows")
    if await js(page, "!!document.querySelector('#exp')?.textContent.includes(" + json.dumps(q["explanation"][:40]) + ")"):
        fail(f"{q['id']}: English explanation shown together with the mini-lesson")
    for sel in ("#exp .btn.lnk",):
        hs = await js(page, f"[...document.querySelectorAll('{sel}')].map(b=>b.getBoundingClientRect().height)")
        if not hs or min(hs) < 44:
            fail(f"{q['id']}: link buttons {hs} (< 44 px)")


async def practice(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    ctx, page, errors = await open_app(browser, scheme)
    await learn_ready(page)
    await page.select_option("#pTop", "msg")
    await page.select_option("#pN", "999")
    await page.tap("#goPrac")
    # With every question covered, the "plain" case (no mini-lesson) is tested by without_learn.
    plain = any(q["id"] not in LESSONS for q in BANK if q["topic"] == "msg")
    done = {"single": False, "multi": False, "plain": not plain, "sheet": False}
    total = await js(page, "document.querySelectorAll('#grid button').length")
    for _ in range(total):
        q = await current(page)
        has = q["id"] in LESSONS
        kind = "plain" if not has else ("multi" if len(q["answers"]) > 1 else "single")
        if done[kind] and done["sheet"]:
            await tap_next(page)
            continue
        order, picks = await answer(page, q)
        await page.tap("#check")
        if has:
            await check_lesson(page, q, order, picks, fail)
            nb = await js(page, "(()=>{const r=document.querySelector('#next').getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight})()")
            if not nb:
                fail(f"{q['id']}: 'Avanti' not visible with the mini-lesson open")
            if not done["sheet"]:
                await sheet_checks(page, q, fail)
                done["sheet"] = True
        else:
            if await js(page, "!!document.querySelector('#exp .ln')"):
                fail(f"{q['id']}: mini-lesson shown for a question without one")
            if (q["explanation"][:40]) not in await page.text_content("#exp"):
                fail(f"{q['id']}: explanation missing without mini-lesson")
        done[kind] = True
        if all(done.values()):
            break
        await tap_next(page)
    for k, v in done.items():
        if not v:
            fail(f"practice: case {k} not reached")
    if await js(page, "document.documentElement.scrollWidth > 360"):
        fail("horizontal scroll in practice")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()


async def sheet_checks(page, q, fail):
    before = await js(page, "[document.querySelector('#qText').textContent,document.querySelector('#opts').innerHTML,document.querySelector('#qpos').textContent]")
    m = LESSONS[q["id"]]
    kinds = ["top:"] + (["cmp:"] if m.get("cmp") else []) + (["gl:"] if m.get("gl") else [])
    for kind in kinds:
        await page.tap(f"#exp [data-sh^='{kind}']")
        if await js(page, "document.querySelector('#sheet').classList.contains('hide')"):
            fail(f"{kind} sheet did not open")
            continue
        if kind == "cmp:" and not await js(page, "!!document.querySelector('#shB .tblw table.cmp')"):
            fail("comparison sheet without table")
        if kind == "top:" and not await js(page, "!!document.querySelector('#shB .ln-topic')"):
            fail("topic sheet without lesson")
        h = await js(page, "document.querySelector('#shX').getBoundingClientRect().height")
        if h < 44:
            fail(f"Chiudi button {h:.0f}px high")
        if await js(page, "document.documentElement.scrollWidth > 360"):
            fail(f"{kind} sheet widens the page")
        await page.keyboard.press("a")  # must not answer the question under the sheet
        await page.tap("#shX")
        if not await js(page, "document.querySelector('#sheet').classList.contains('hide')"):
            fail(f"{kind} sheet did not close")
    after = await js(page, "[document.querySelector('#qText').textContent,document.querySelector('#opts').innerHTML,document.querySelector('#qpos').textContent]")
    if before != after:
        fail("question state changed after using the sheet")


async def exam_and_review(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    # Every question without a mini-lesson counts as already seen, so the sprint picks lessons first.
    seen = {q["id"]: {"n": 1, "c": 1, "f": 1, "r": 0, "d": ""} for q in BANK if q["id"] not in LESSONS}
    wrong_id = sorted(LESSONS)[0]
    ctx, page, errors = await open_app(browser, scheme, {"saa_ver": 2, "saa_q": seen, "saa_wrong": [wrong_id]})
    await learn_ready(page)
    await page.tap("#goSprint")
    for i in range(10):
        if await js(page, "!document.querySelector('#exp').classList.contains('hide') || !!document.querySelector('#exam .ln, #exam [data-sh]')"):
            fail("lesson or links visible during the sprint")
        if not await js(page, "document.querySelector('#tbGl').classList.contains('hide')"):
            fail("glossary button visible during the sprint")
        await page.tap("#opts .opt >> nth=0")
        await tap_next(page)
    await page.tap("#rvSubmit")
    await page.tap("#rvYes")
    await page.select_option("#filt", "a")
    n = await js(page, "document.querySelectorAll('#rev .item .ln').length")
    if n < 1:
        fail("no mini-lesson in the sprint review")
    await page.tap("#home2")
    # Ripassa errori
    await page.tap("#goWrong")
    q = await current(page)
    await answer(page, q, wrong=False)
    await page.tap("#check")
    if q["id"] in LESSONS and not await js(page, "!!document.querySelector('#exp .ln')"):
        fail("no mini-lesson in Ripassa errori")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()


async def atlas(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    ctx, page, errors = await open_app(browser, scheme)
    await learn_ready(page)
    await page.tap('#tabs button[data-v="atlas"]')
    n = await js(page, "[...document.querySelectorAll('#tcards .tcard[id^=t-]')].filter(s=>s.querySelector('.ln-topic')).length")
    if n != len(TOPICS):
        fail(f"atlas: lesson in {n} topics, expected {len(TOPICS)}")
    # Spec 025 (research R5): every topic card has a diagram with "Come leggere lo schema", and no horizontal scroll.
    dg = await js(page, f"{json.dumps(list(TOPICS))}.filter(k=>!document.querySelector('#t-'+k+' .dg svg'))")
    if dg:
        fail(f"atlas: topics without a diagram {dg}")
    if await js(page, "document.documentElement.scrollWidth > 360"):
        fail("atlas: horizontal scroll")
    cov = await js(page, "document.querySelectorAll('#tcards .lcov').length")
    if cov != len(TOPICS):
        fail(f"atlas: {cov} coverage lines")
    cmps = await js(page, "document.querySelectorAll('#t-cmp [data-sh^=cmp]').length")
    if cmps != len(LEARN["compare"]):
        fail(f"atlas: {cmps} comparisons listed, expected {len(LEARN['compare'])}")
    await page.tap('#jump [data-j="cmp"]')
    await page.tap("#t-cmp [data-sh^=cmp] >> nth=0")
    if await js(page, "document.querySelector('#sheet').classList.contains('hide')"):
        fail("atlas: comparison did not open")
    if await js(page, "document.documentElement.scrollWidth > 360"):
        fail("atlas: comparison widens the page")
    await page.tap("#shX")
    hs = await js(page, "[...document.querySelectorAll('#tcards .btn.lnk')].map(b=>b.getBoundingClientRect().height)")
    if min(hs) < 44:
        fail(f"atlas: link button {min(hs):.0f}px high")
    if await js(page, "document.documentElement.scrollWidth > 360"):
        fail("atlas: horizontal scroll")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()


async def without_learn(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    async def missing(route):
        await route.fulfill(status=404, body="")
    ctx, page, errors = await open_app(browser, scheme, route=missing)
    await page.wait_for_timeout(500)
    if not await js(page, "document.querySelector('#tabGl').classList.contains('hide')"):
        fail("no learn.json: the Glossario tab is shown")
    await page.select_option("#pTop", "msg")
    await page.tap("#goPrac")
    q = await current(page)
    await answer(page, q)
    await page.tap("#check")
    if await js(page, "!!document.querySelector('#exp .ln')") or q["explanation"][:40] not in await page.text_content("#exp"):
        fail("no learn.json: explanation not shown as before")
    failures.extend(f"[{scheme}] no learn.json: page error {e}" for e in errors)
    await ctx.close()

    async def slow(route):
        await asyncio.sleep(3)
        await route.continue_()
    ctx = await browser.new_context(viewport={"width": 360, "height": 780})
    await ctx.route("**/learn.json", slow)
    page = await ctx.new_page()
    await page.goto(URL)
    try:
        await page.wait_for_function("!document.querySelector('#goPrac').disabled", timeout=2500)
    except Exception:
        fail("slow learn.json delays the home")
    await ctx.close()


async def main() -> int:
    failures = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for scheme in ("light", "dark"):
            await practice(browser, scheme, failures)
            await exam_and_review(browser, scheme, failures)
            await atlas(browser, scheme, failures)
        await without_learn(browser, "light", failures)
        await browser.close()
    for f in failures:
        print("FAIL", f)
    print("OK" if not failures else f"{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
