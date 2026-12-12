#!/usr/bin/env python3
"""Exam mode test (docs/specs/012-exam-mode.md) on a phone viewport, light and dark theme.

Checks: no domain hint during the exam; review page with counts, filters and jumps;
reload in the middle of an exam and resume; abandon with confirmation; hand-in with
confirmation and time used; an exam whose time is over can only be handed in.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/exam_test.py
"""
import asyncio
import sys
from playwright.async_api import async_playwright

URL = "http://localhost:8791/index.html"


async def js(page, expr):
    return await page.evaluate(expr)


async def visible(page, sel):
    return await js(page, f"(() => {{const e = document.querySelector('{sel}'); return !!e && !e.closest('.hide') && e.getClientRects().length > 0}})()")


async def answer_current(page):
    multi = await visible(page, "#qMulti")
    need = (3 if "three" in await page.text_content("#qMulti") else 2) if multi else 1  # Choose three: spec 024
    opts = await page.query_selector_all("#opts .opt")
    for i in range(need):
        await opts[i].tap()


async def start_exam(page):
    await page.wait_for_function("!document.querySelector('#goExam').disabled")
    await page.tap("#goExam")
    await page.wait_for_selector("#exam:not(.hide)")


async def run(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    ctx = await browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True,
                                    color_scheme=scheme)
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    await page.goto(URL)
    await start_exam(page)

    # 1. No hints: neither domain nor topic is shown during the exam.
    if await visible(page, "#qDom") or await visible(page, "#qTop"):
        fail("domain or topic visible during the exam")

    # 2. Answer questions 1-3, flag question 2, then reach the review page from the last question.
    for n in range(3):
        await answer_current(page)
        if n == 1:
            await page.tap("#flag")
        await page.tap("#next")
    await page.tap("#grid button:last-child")
    if (await js(page, "document.querySelector('#next').textContent")).strip() != "Revisione →":
        fail("last question: Avanti does not become 'Revisione →'")
    await page.tap("#next")
    if not await visible(page, "#revw") or await visible(page, "#qbox"):
        fail("review page not shown after the last question")
    summary = await js(page, "document.querySelector('#rvSum').textContent")
    if "Risposte date: 3/65" not in summary or "senza risposta: 62" not in summary or "segnate: 1" not in summary:
        fail(f"wrong review summary: {summary!r}")
    if await js(page, "document.querySelectorAll('#rvList .rvi').length") != 65:
        fail("review list does not show 65 questions")
    await page.tap("#rvF [data-rf=u]")
    if await js(page, "document.querySelectorAll('#rvList .rvi').length") != 62:
        fail("filter 'Senza risposta' does not show 62 questions")
    await page.tap("#rvF [data-rf=f]")
    flagged = await js(page, "[...document.querySelectorAll('#rvList .rvi')].map(b => b.dataset.ri)")
    if flagged != ["1"]:
        fail(f"filter 'Segnate' shows {flagged}, expected question 2 only")

    # Phone layout of the review page.
    small = await js(page, "[...document.querySelectorAll('#revw button')].filter(b => b.getBoundingClientRect().height < 44).length")
    if small:
        fail(f"{small} button(s) on the review page lower than 44 px")
    await page.set_viewport_size({"width": 360, "height": 780})
    if await js(page, "document.documentElement.scrollWidth > document.documentElement.clientWidth"):
        fail("360px: horizontal scroll on the review page")
    await page.set_viewport_size({"width": 390, "height": 844})

    # 3. Jump back to question 2, then return to the review page.
    await page.tap("#rvList .rvi")
    if await js(page, "document.querySelector('#qpos').textContent") != "2/65":
        fail("jump from the review page did not open question 2")
    if not await visible(page, "#toRev"):
        fail("'Torna alla revisione' not shown after visiting the review page")
    await page.tap("#toRev")
    if not await visible(page, "#revw"):
        fail("'Torna alla revisione' does not reopen the review page")
    await page.tap("#rvBack")

    # 4. Change the answer of the current question and reload at once, without moving to another question:
    #    the home page must offer to resume the exam with that answer.
    opts = await page.query_selector_all("#opts .opt")
    await opts[-1].tap()
    chosen = await js(page, "[...document.querySelectorAll('#opts .opt.sel')].map(b => b.textContent).sort()")
    before = await js(page, "JSON.parse(localStorage.getItem('saa_exam'))")
    await page.reload()
    await page.wait_for_function("!document.querySelector('#goExam').disabled")
    if not await visible(page, "#resume"):
        fail("no 'Esame in corso' card after a reload")
    card = await js(page, "document.querySelector('#resume').textContent")
    if "3/65 risposte date" not in card:
        fail(f"resume card does not show the answers given: {card!r}")
    await page.tap("#goExam")
    msg = await js(page, "document.querySelector('#resMsg').textContent")
    if "prima di iniziarne uno nuovo" not in msg or await visible(page, "#exam"):
        fail("a new exam could start while one is in progress")
    await page.tap("#resGo")
    await page.wait_for_selector("#exam:not(.hide)")
    after = await js(page, "JSON.parse(localStorage.getItem('saa_exam'))")
    if [(i["id"], i["o"], i["sel"], i["f"]) for i in before["items"]] != [(i["id"], i["o"], i["sel"], i["f"]) for i in after["items"]]:
        fail("resumed exam differs from the saved one (questions, order, answers or flags)")
    if after["end"] != before["end"]:
        fail("the timer end changed after resuming")
    if await js(page, "document.querySelector('#qpos').textContent") != "2/65":
        fail("resumed exam is not on the last viewed question")
    if await js(page, "[...document.querySelectorAll('#opts .opt.sel')].map(b => b.textContent).sort()") != chosen:
        fail("answer given just before the reload was lost")
    if not await js(page, "document.querySelector('#flag').classList.contains('on')"):
        fail("flag of the current question lost after resuming")

    # 5. Abandon needs a confirmation.
    await page.tap("#quit")
    if not await visible(page, "#conf") or await visible(page, "#home"):
        fail("'Esci senza salvare' closed the exam without a confirmation")
    await page.tap("#qNo")
    if not await visible(page, "#exam"):
        fail("'Continua l'esame' left the exam")
    await page.tap("#quit")
    await page.tap("#qYes")
    if not await visible(page, "#home") or await visible(page, "#resume"):
        fail("abandon did not return home or the resume card is still shown")
    if await js(page, "localStorage.getItem('saa_exam')") is not None:
        fail("abandoned exam still saved")

    # 6. Hand in from the review page, with a confirmation, and see the time used.
    hist_before = await js(page, "(JSON.parse(localStorage.getItem('saa_hist')) || []).length")
    await start_exam(page)
    await answer_current(page)
    await page.tap("#finish")
    if not await visible(page, "#revw"):
        fail("'Consegna' does not open the review page")
    await page.tap("#rvSubmit")
    conf = await js(page, "document.querySelector('#rvConf').textContent")
    if "64 domande senza risposta" not in conf or not await visible(page, "#rvYes"):
        fail(f"hand-in confirmation missing or wrong: {conf!r}")
    await page.tap("#rvYes")
    await page.wait_for_selector("#res:not(.hide)")
    sd = await js(page, "document.querySelector('#sd').textContent")
    if "tempo usato" not in sd:
        fail(f"time used missing from the result: {sd!r}")
    if await js(page, "(JSON.parse(localStorage.getItem('saa_hist')) || []).length") != hist_before + 1:
        fail("handed-in exam not added to the history")
    if await js(page, "localStorage.getItem('saa_exam')") is not None:
        fail("handed-in exam still saved")

    # 7. Time over while the app was closed: only 'Vedi risultato' is offered, and it hands the exam in.
    await page.tap("#home2")
    await start_exam(page)
    await answer_current(page)
    await js(page, "(() => {const x = JSON.parse(localStorage.getItem('saa_exam')); x.end = Date.now() - 1000; localStorage.setItem('saa_exam', JSON.stringify(x))})()")
    await page.reload()
    await page.wait_for_function("!document.querySelector('#goExam').disabled")
    if (await js(page, "document.querySelector('#resGo')?.textContent || ''")) != "Vedi risultato":
        fail("expired exam does not offer 'Vedi risultato'")
    await page.tap("#resGo")
    await page.wait_for_selector("#res:not(.hide)", timeout=5000)
    if "tempo usato 130:00" not in await js(page, "document.querySelector('#sd').textContent"):
        fail("expired exam: time used is not 130:00")

    # 8. A corrupt saved exam is discarded instead of breaking the page.
    await js(page, "localStorage.setItem('saa_exam', JSON.stringify({v: 1, end: Date.now() + 60000, cur: 0, items: [{id: 'q-9999', o: [0], sel: [], f: false}]}))")
    await page.reload()
    await page.wait_for_function("!document.querySelector('#goExam').disabled")
    if await visible(page, "#resume") or await js(page, "localStorage.getItem('saa_exam')") is not None:
        fail("corrupt saved exam not discarded")

    for e in errors:
        fail(f"page error: {e}")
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
