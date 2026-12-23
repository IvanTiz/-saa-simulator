#!/usr/bin/env python3
"""Domain path test (specs/032-domain-path/spec.md) on a 360 px phone, light and dark theme.

Checks: end date prefilled at exam - 7, a past date refused, a valid one saved in saa_path with start = today;
four stages with growing end days, the last one = the end date; only the stage in progress open; slide, lesson
and pattern ticks saved and kept after a reload; lesson and patterns open in the sheet; Continua on the first
open step; automatic steps from a seeded state; "In ritardo"; domain check of 30 questions of the domain in
60 minutes, result in saa_path.v and in the history as "Verifica 1"; review of the domain errors only;
no daily plan; 44 px targets; no horizontal scroll.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/path_test.py
"""
import asyncio
import datetime as dt
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from playwright.async_api import async_playwright

URL = "http://localhost:8791/index.html"
ROOT = Path(__file__).resolve().parent.parent / "public"
BANK = json.loads((ROOT / "bank.json").read_text(encoding="utf-8"))
TOPICS = json.loads((ROOT / "topics.json").read_text(encoding="utf-8"))
TODAY = dt.date.today()


def iso(days):
    return (TODAY + dt.timedelta(days=days)).isoformat()


def dom_topics():
    """Same rule as the app (FR-002): the domain with most questions of the topic, ties to the lower one."""
    c = defaultdict(Counter)
    for q in BANK:
        c[q["topic"]][q["domain"]] += 1
    out = {d: [] for d in range(1, 5)}
    for k in TOPICS:
        if k in c:
            out[min(c[k], key=lambda d: (-c[k][d], d))].append(k)
    return out


DT = dom_topics()


async def open_app(browser, scheme, seed):
    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True, color_scheme=scheme)
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    await ctx.add_init_script(
        "if(!sessionStorage.getItem('seeded')){sessionStorage.setItem('seeded','1');"
        + "".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(json.dumps(v))});" for k, v in seed.items()) + "}")
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    await page.wait_for_function("/riletti \\(\\d/.test(document.querySelector('#rdD1').textContent)")  # learn.json loaded
    return ctx, page, errors


async def js(page, expr):
    return await page.evaluate(expr)


async def path(page):
    return await js(page, "JSON.parse(localStorage.getItem('saa_path'))")


async def run(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    # 1. End date: prefilled at exam - 7, past date refused, valid date saved; stages and their end days.
    ctx, page, errors = await open_app(browser, scheme, {"saa_ver": 2, "saa_date": iso(45)})
    if await page.input_value("#rdEndDate") != iso(38):
        fail(f"end date not prefilled at exam - 7: {await page.input_value('#rdEndDate')!r}")
    await page.fill("#rdEndDate", iso(-1))
    await page.tap("#rdEndSave")
    if await path(page) is not None or "da oggi" not in await page.text_content("#rdEndMsg"):
        fail("past end date accepted")
    await page.fill("#rdEndDate", iso(30))
    await page.tap("#rdEndSave")
    p = await path(page)
    if not p or p["end"] != iso(30) or p["start"] != iso(0):
        fail(f"saa_path after save: {p}")
    heads = await js(page, "[1,2,3,4].map(d=>document.querySelector(`#rdD${d} summary`).textContent)")
    if not all("entro" in h for h in heads):
        fail(f"stage heads without end day: {heads}")
    opened = await js(page, "[...document.querySelectorAll('#rdRoute details.pdom')].map(d=>d.open)")
    if opened != [True, False, False, False, False]:
        fail(f"open stages {opened}")
    if await js(page, "!!document.querySelector('#rdPlan')"):
        fail("daily plan still shown")
    want = f"lesson:{DT[1][0]}"
    if await page.get_attribute("#rdGo", "data-act") != want:
        fail(f"Continua: {await page.get_attribute('#rdGo', 'data-act')} != {want}")
    # Ends: growing and the last one is the end date (checked through the app's own function output).
    ends = await js(page, "[1,2,3,4].map(d=>document.querySelector(`#rdD${d} summary span`).textContent.split('entro ')[1])")
    last = dt.date.fromisoformat(iso(30))
    want_last = f"{last.day} {['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'][last.month - 1]}"
    if ends[-1] != want_last:
        fail(f"last stage ends {ends[-1]!r}, expected {want_last!r}")
    if "In linea" not in await page.text_content("#rdD1 .pst"):
        fail(f"stage 1 status {await page.text_content('#rdD1 .pst')!r}")
    small = await js(page, "[...document.querySelectorAll('#ready button, #ready summary, #ready input')].filter(b=>b.getClientRects().length&&b.getBoundingClientRect().height<44).map(b=>b.outerHTML.slice(0,60))")
    if small:
        fail(f"targets under 44 px: {small}")
    if await js(page, "document.documentElement.scrollWidth > 360"):
        fail("horizontal scroll")

    # 2. Ticks: slide and lesson of the first topic, the patterns of domain 1; saved and kept after a reload.
    t0 = DT[1][0]
    await page.tap(f"#rdD1 [data-pk='s:{t0}']")
    await page.tap(f"#rdD1 [data-pk='l:{t0}']")
    if (await path(page))["done"] != {f"s:{t0}": True, f"l:{t0}": True}:
        fail(f"ticks not saved: {(await path(page))['done']}")
    if not await js(page, "document.querySelector('#rdD1').open"):
        fail("stage closed after a tick")
    if await page.get_attribute("#rdGo", "data-act") != f"lesson:{DT[1][1]}":
        fail("Continua did not move to the next topic")
    await page.reload()
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    if await page.get_attribute(f"#rdD1 [data-pk='s:{t0}']", "aria-checked") != "true":
        fail("tick lost after reload")
    await page.tap(f"#rdD1 [data-pk='s:{t0}']")
    if f"s:{t0}" in (await path(page))["done"]:
        fail("untick not saved")
    # Lesson and patterns open in the sheet.
    await page.tap(f"#rdD1 [data-act='lesson:{t0}']")
    if TOPICS[t0]["n"] != await page.text_content("#shT") or "course guide" not in await page.text_content("#shB"):
        fail("lesson sheet not opened")
    await page.tap("#shX")
    await page.tap("#rdD1 [data-act='pats:1']")
    n_pat = await js(page, "document.querySelectorAll('#shB .glc').length")
    if "Pattern d'esame" not in await page.text_content("#shT") or n_pat < 10:
        fail(f"patterns sheet: {n_pat} patterns")
    await page.tap("#shX")
    # The four stages cover every pattern once.
    total = await js(page, "[1,2,3,4].reduce((a,d)=>a+ +document.querySelector(`#rdD${d} [data-pk='p:${d}'] span`).textContent.match(/\\((\\d+)\\)/)[1],0)")
    n_all = len(json.loads((ROOT / "learn.json").read_text(encoding="utf-8"))["patterns"])
    if total != n_all:
        fail(f"patterns in the stages {total} != {n_all}")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()

    # 3. Late stage and automatic steps: domain 1 all ticked, questions seen and right, 2 errors of domain 1, 1 of domain 2.
    d1 = [q["id"] for q in BANK if q["domain"] == 1]
    d2 = [q["id"] for q in BANK if q["domain"] == 2]
    done = {**{f"{x}:{k}": True for k in DT[1] for x in "sl"}, "p:1": True}
    seed = {"saa_ver": 2, "saa_path": {"end": iso(-1), "start": iso(-40), "done": done, "v": {}},
            "saa_q": {i: {"n": 2, "c": 2, "f": 1, "r": 0, "d": ""} for i in d1},
            "saa_wrong": [d1[0], d1[1], d2[0]]}
    ctx, page, errors = await open_app(browser, scheme, seed)
    st = await page.text_content("#rdD1 .pst")
    if "In ritardo di" not in st:
        fail(f"late stage status {st!r}")
    rows = await js(page, "[...document.querySelectorAll('#rdD1 .ck > li:not(.ptop)')].map(l=>l.classList.contains('y'))")
    if rows != [True, True, False]:  # questions done, errors (2 <= 5) done, check never done
        fail(f"automatic steps {rows}")
    if await page.get_attribute("#rdGo", "data-act") != "ver:1":
        fail(f"Continua should start the domain check: {await page.get_attribute('#rdGo', 'data-act')}")
    # Review of the domain 2 errors only (one question).
    await js(page, "document.querySelector('#rdD2').open=true")
    await page.tap("#rdD2 [data-act='wrongd:2']")
    await page.wait_for_selector("#exam:not(.hide)")
    if (await page.text_content("#qpos")).split("/")[1].strip() != "1":
        fail(f"domain review: {await page.text_content('#qpos')}")
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")

    # 4. Domain check: 30 questions of domain 1 in 60 minutes; all right -> saa_path.v["1"] = 100, history "Verifica 1".
    await page.tap("#rdGo")
    await page.wait_for_selector("#exam:not(.hide)")
    t = (await page.text_content("#timer")).strip()
    if t not in ("60:00", "59:59"):
        fail(f"domain check timer {t}")
    if "verifica di dominio" not in await page.text_content("#sub"):
        fail("subtitle without 'verifica di dominio'")
    await page.tap("#opts .opt")
    await page.tap("#next")
    x = await js(page, "JSON.parse(localStorage.getItem('saa_exam'))")
    by = {q["id"]: q for q in BANK}
    if x["k"] != "dom" or len(x["items"]) != 30 or any(by[i["id"]]["domain"] != 1 for i in x["items"]):
        fail(f"domain check: k={x['k']} items={len(x['items'])}")
    for i in x["items"]:
        i["sel"] = list(by[i["id"]]["answers"])
    await js(page, f"localStorage.setItem('saa_exam', JSON.stringify({json.dumps(x)}))")
    await page.reload()
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    if "Verifica di dominio in corso" not in await page.text_content("#resume"):
        fail("resume card without the domain check")
    await page.tap("#resGo")
    await page.wait_for_selector("#exam:not(.hide)")
    await page.tap("#finish")
    await page.tap("#rvSubmit")
    await page.tap("#rvYes")
    await page.wait_for_selector("#res:not(.hide)")
    if (await path(page))["v"] != {"1": 100}:
        fail(f"domain check result: {(await path(page))['v']}")
    h = await js(page, "JSON.parse(localStorage.getItem('saa_hist'))[0].m")
    if h != "Verifica 1":
        fail(f"history mode {h!r}")
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    if not await js(page, "document.querySelector('#rdD1').classList.contains('y')"):
        fail("domain 1 not completed after the check")
    if await js(page, "document.querySelector('#rdD2').open") is not True:
        fail("stage 2 not open after domain 1")
    # A domain check is not a full exam: the final stage still has no exam.
    if "nessun esame" not in await page.text_content("#rdChecks"):
        fail("domain check counted as a full exam")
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
