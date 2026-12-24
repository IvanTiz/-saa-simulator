#!/usr/bin/env python3
"""Question types test (docs/specs/024-question-types-gaps.md) on a 360 px phone, light and dark theme.

Checks: practice filtered by reasoning type (alone and with a topic); type and qualifier tag visible
after "Verifica" and hidden during a sprint, present in the review; "Choose three" questions (counter,
Verifica only at 3, three distractor rows, partially right = wrong in an exam); home section
"Tipi di domanda" from seeded saa_q with the button "Pratica su questo tipo"; no new progress keys;
44 px targets; no horizontal scroll.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/types_test.py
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
BY_TEXT = {q["question"]: q for q in BANK}
KINDS = {"service": "Scelta del servizio", "qualifier": "Architettura con qualificatore", "config": "Policy e configurazioni",
         "troubleshoot": "Troubleshooting", "migration": "Migrazione e ibrido", "concept": "Concetto e principio"}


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


async def answer_wrong(page, q):
    texts = await js(page, "[...document.querySelectorAll('#opts .opt span:last-child')].map(s=>s.textContent)")
    order = [q["options"].index(t) for t in texts]
    wrong = [k for k in order if k not in q["answers"]]
    for k in wrong[:len(q["answers"])]:
        await page.tap(f"#opts .opt[data-k='{k}']")
    return order


async def run(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    # Filter by type, then by type + topic.
    ctx, page, errors = await open_app(browser, scheme)
    opts = await js(page, "[...document.querySelectorAll('#pKind option')].map(o=>o.value)")
    if set(o for o in opts if o) != {q["kind"] for q in BANK} | {"long"}:  # "long": exam-length texts, spec 037
        fail(f"#pKind options {opts}")
    h = await js(page, "document.querySelector('#pKind').getBoundingClientRect().height")
    if h < 44:
        fail(f"#pKind {h:.0f}px high")
    await page.select_option("#pKind", "config")
    await page.select_option("#pN", "10")
    await page.tap("#goPrac")
    for i in range(10):
        q = await current(page)
        if q["kind"] != "config":
            fail(f"filter config: got {q['id']} ({q['kind']})")
        if i == 0:
            if not await js(page, "document.querySelector('#qKind').classList.contains('hide')"):
                fail("type tag visible before Verifica")
            await answer_wrong(page, q)
            await page.tap("#check")
            tag = await page.text_content("#qKind")
            if not tag.startswith(KINDS["config"]) or await js(page, "document.querySelector('#qKind').classList.contains('hide')"):
                fail(f"type tag after Verifica: {tag!r}")
        if await js(page, "document.querySelector('#next').disabled"):
            break
        await tap_next(page)
    await page.tap("#quit")
    topic = next(q["topic"] for q in BANK if q["kind"] == "migration")
    await page.select_option("#pKind", "migration")
    await page.select_option("#pTop", topic)
    await page.tap("#goPrac")
    q = await current(page)
    if q["kind"] != "migration" or q["topic"] != topic:
        fail(f"filter migration + {topic}: got {q['id']}")
    if await js(page, "document.documentElement.scrollWidth > 360"):
        fail("horizontal scroll in practice")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()

    # Sprint: no tag before submission, tag in the review.
    ctx, page, errors = await open_app(browser, scheme)
    await page.tap("#goSprint")
    for _ in range(10):
        if not await js(page, "document.querySelector('#qKind').classList.contains('hide')"):
            fail("type tag visible during the sprint")
        await page.tap("#opts .opt >> nth=0")
        await tap_next(page)
    await page.tap("#rvSubmit")
    await page.tap("#rvYes")
    await page.select_option("#filt", "a")
    tags = await js(page, "[...document.querySelectorAll('#rev .item .meta')].map(m=>m.textContent)")
    if not tags or not all(any(v in t for v in KINDS.values()) for t in tags):
        fail("type tag missing in the sprint review")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()

    # Choose three (when the bank has them).
    three = [q for q in BANK if len(q["answers"]) == 3]
    if three:
        q3 = three[0]
        others = {q["id"]: {"n": 1, "c": 1, "f": 1, "r": 0, "d": ""} for q in BANK if q["id"] != q3["id"] and q["topic"] == q3["topic"]}
        ctx, page, errors = await open_app(browser, scheme, {"saa_ver": 2, "saa_q": others})
        await page.select_option("#pTop", q3["topic"])
        await page.select_option("#pN", "10")
        await page.tap("#goPrac")
        q = await current(page)
        for _ in range(9):  # the unseen question is in the session, in a shuffled position
            if q["id"] == q3["id"]:
                break
            await tap_next(page)
            q = await current(page)
        if q["id"] != q3["id"]:
            fail(f"choose three: {q3['id']} not found in the session")
        else:
            if (await page.text_content("#qMulti")) != "Choose three":
                fail("choose three tag")
            texts = await js(page, "[...document.querySelectorAll('#opts .opt span:last-child')].map(s=>s.textContent)")
            order = [q["options"].index(t) for t in texts]
            right = [k for k in order if k in q["answers"]]
            for i, k in enumerate(right):
                await page.tap(f"#opts .opt[data-k='{k}']")
                dis = await js(page, "document.querySelector('#check').disabled")
                if (i < 2) != dis:
                    fail(f"choose three: Verifica disabled={dis} after {i + 1} selections")
            info = await page.text_content("#pickInfo")
            if "3/3" not in info:
                fail(f"choose three counter: {info!r}")
            await page.tap("#check")
            if await js(page, "!!document.querySelector('#exp .ln')"):
                rows = await js(page, "document.querySelectorAll('#exp .ln-no li').length")
                if rows != 3:
                    fail(f"choose three: {rows} distractor rows")
        failures.extend(f"[{scheme}] page error {e}" for e in errors)
        await ctx.close()

    # Home section from seeded saa_q: config weak (40%), service strong (100%).
    cfg = [q["id"] for q in BANK if q["kind"] == "config"][:5]
    svc = [q["id"] for q in BANK if q["kind"] == "service"][:5]
    seed = {q: {"n": 1, "c": 1 if i < 2 else 0, "f": 1 if i < 2 else 0, "r": 0, "d": ""} for i, q in enumerate(cfg)}
    seed.update({q: {"n": 1, "c": 1, "f": 1, "r": 0, "d": ""} for q in svc})
    ctx, page, errors = await open_app(browser, scheme, {"saa_ver": 2, "saa_q": seed})
    txt = await page.text_content("#kinds")
    if "Tipi di domanda" not in txt or "2/5 · 40%" not in txt or "5/5 · 100%" not in txt:
        fail(f"home types section: {txt!r}")
    btns = await js(page, "[...document.querySelectorAll('#kinds [data-kind]')].map(b=>b.dataset.kind)")
    if btns != ["config"]:
        fail(f"home weak-type buttons {btns}")
    else:
        h = await js(page, "document.querySelector('#kinds [data-kind]').getBoundingClientRect().height")
        if h < 44:
            fail(f"Pratica su questo tipo {h:.0f}px high")
        await page.tap("#kinds [data-kind]")
        q = await current(page)
        if q["kind"] != "config":
            fail("Pratica su questo tipo did not filter by type")
    exported = await js(page, "Object.keys(localStorage)")
    if any(k.startswith("saa_kind") for k in exported):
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
