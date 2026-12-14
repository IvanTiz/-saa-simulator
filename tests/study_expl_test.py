#!/usr/bin/env python3
"""Study explanation test (specs/027-study-explanations, quickstart.md) on a 360 px phone, light and dark theme.

Scenario 1: after "Verifica" the classification line "Dominio N · Pilastro · Task" appears; each pattern chip
is at least 44 px high and opens the sheet of its own pattern; a question without `pat` shows only the text.

Scenarios 2-8: the "Spiegazione di studio" sheet (wrong, right and multiple answers with shuffled letters,
layout at 360 px, offline, a question without explanation, exam lock and review after hand-in).

Scenario 9: progress that contains deleted question ids (out-of-scope answers replaced in spec 027)
must not break the app: no page errors, the deleted id is not in the review list, a saved exam
with it is dropped instead of resumed.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/study_expl_test.py
"""
import asyncio
import json
import sys
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = "http://localhost:8791/index.html"
BANK = json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))
BY_ID = {q["id"]: q for q in BANK}
BY_TEXT = {q["question"]: q for q in BANK}
LEARN = json.loads((ROOT / "public" / "learn.json").read_text(encoding="utf-8"))
DELETED = "q-0518"
STUDY_IDS = json.loads((ROOT / "public" / "study" / "index.json").read_text(encoding="utf-8"))["ids"]
L = "ABCDEF"
PILLAR = {1: "Sicurezza", 2: "Resilienza", 3: "Prestazioni", 4: "Costi"}
DN = {1: "Design Secure Architectures", 2: "Design Resilient Architectures",
      3: "Design High-Performing Architectures", 4: "Design Cost-Optimized Architectures"}


async def js(page, expr):
    return await page.evaluate(expr)


async def open_app(browser, scheme, seed=None):
    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True,
                                    color_scheme=scheme)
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


async def start_practice(page, topic):
    await page.wait_for_function("!document.querySelector('#tabGl').classList.contains('hide')")  # learn.json loaded
    await page.select_option("#pTop", topic)
    await page.select_option("#pN", "999")
    await page.tap("#goPrac")
    await page.wait_for_selector("#exam:not(.hide)")


async def check_answer(page):
    q = BY_TEXT[await page.text_content("#qText")]
    await page.tap(f"#opts .opt[data-k='{q['answers'][0]}']")
    if len(q["answers"]) > 1:
        await page.tap(f"#opts .opt[data-k='{q['answers'][1]}']")
    await page.tap("#check")
    return q


async def classification(browser, scheme, failures):
    """Scenario 1 of quickstart.md."""
    def fail(msg):
        failures.append(f"[{scheme}] classification: {msg}")

    ctx, page, errors = await open_app(browser, scheme)
    await start_practice(page, "sgnacl")  # every question of this topic has a pattern
    q = await check_answer(page)
    want = f"Dominio {q['domain']} · {PILLAR[q['domain']]} · Task {q['task']}"
    line = await js(page, "(()=>{const s=document.querySelector('#exp .cls > span');return s?{t:s.textContent,title:s.title}:null})()")
    if not line or line["t"] != want:
        fail(f"{q['id']}: line {line and line['t']!r}, expected {want!r}")
    elif not line["title"].startswith(DN[q["domain"]]) or q["task"] not in line["title"]:
        fail(f"{q['id']}: title {line['title']!r} without the domain and task titles")
    chips = await js(page, "[...document.querySelectorAll('#exp .cls .chip')].map(b=>({sh:b.dataset.sh,h:b.getBoundingClientRect().height,t:b.textContent}))")
    if [c["sh"] for c in chips] != [f"pat:{p}" for p in q.get("pat", [])]:
        fail(f"{q['id']}: chips {[c['sh'] for c in chips]}, expected {q.get('pat')}")
    for c in chips:
        if c["h"] < 44:
            fail(f"{q['id']}: chip {c['sh']} is {c['h']} px high (< 44)")
        if not c["t"].startswith("Pattern: "):
            fail(f"{q['id']}: chip label {c['t']!r}")
    if chips:
        pid = chips[0]["sh"][4:]
        await page.tap("#exp .cls .chip")
        await page.wait_for_selector("#sheet:not(.hide)")
        got = await js(page, "(()=>{const d=document.querySelector('#shB details.pat');return d?{id:d.id,open:d.open,n:document.querySelectorAll('#shB details.pat').length,t:document.querySelector('#shB').textContent}:null})()")
        if not got or got["id"] != pid or got["n"] != 1 or not got["open"]:
            fail(f"{q['id']}: sheet {got and (got['id'], got['n'], got['open'])}, expected the open card of {pid}")
        elif LEARN["patterns"][pid]["arch"] not in got["t"]:
            fail(f"{q['id']}: the sheet does not show the architecture of {pid}")
        # T060: the pattern card shows its AWS diagram
        if not await diagram_ok(page, pid):
            fail(f"{q['id']}: diagram of {pid} not loaded in the pattern sheet")
        if await js(page, "document.documentElement.scrollWidth > 360"):
            fail("horizontal scroll with the pattern sheet open")
        await page.tap("#shX")
    if await js(page, "document.documentElement.scrollWidth > 360"):
        fail("horizontal scroll with the classification line")
    await ctx.close()
    # A question without a pattern shows the line without chips.
    ctx, page, errors2 = await open_app(browser, scheme)
    await start_practice(page, "wa")
    total = await js(page, "document.querySelectorAll('#grid button').length")
    for _ in range(total):
        q = await check_answer(page)
        if not q.get("pat"):
            if await js(page, "document.querySelectorAll('#exp .cls').length !== 1 || document.querySelectorAll('#exp .cls .chip').length !== 0"):
                fail(f"{q['id']}: a question without pat must show the line and no chip")
            break
        await page.tap("#next")
    else:
        fail("no question without pat found in wa")
    failures.extend(f"[{scheme}] page error {e}" for e in errors + errors2)
    await ctx.close()


async def goto_question(page, qid):
    """In a practice session of the question's topic, move to qid (tapping Avanti)."""
    await start_practice(page, BY_ID[qid]["topic"])
    total = await js(page, "document.querySelectorAll('#grid button').length")
    for _ in range(total):
        if BY_TEXT[await page.text_content("#qText")]["id"] == qid:
            return True
        await page.tap("#next")
    return False


async def answer_with(page, q, picks):
    for k in picks:
        await page.tap(f"#opts .opt[data-k='{k}']")
    await page.tap("#check")
    order = await js(page, "[...document.querySelectorAll('#opts .opt')].map(b=>+b.dataset.k)")
    return order


async def open_study(page):
    await page.tap("#exp [data-study]")
    await page.wait_for_selector("#sheet:not(.hide)")
    await page.wait_for_function("!!document.querySelector('#shB .st') || /non disponibile/.test(document.querySelector('#shB').textContent)")


async def diagram_ok(page, pid):
    """T060: the pattern diagram public/diagrams/<pid>.png is loaded in the open sheet, with alt text, inside 360 px."""
    sel = f"#shB .dgimg img[src='diagrams/{pid}.png']"
    try:
        await page.wait_for_function(f"(()=>{{const i=document.querySelector(\"{sel}\");return i&&i.complete&&i.naturalWidth>0}})()", timeout=8000)
    except Exception:  # noqa: BLE001
        return False
    return await js(page, f"(()=>{{const i=document.querySelector(\"{sel}\");const r=i.getBoundingClientRect();return !!i.alt && r.right<=361 && r.width>100}})()")


async def study_sheet(browser, scheme, failures):
    """Scenarios 2, 3, 4, 5 and 7 of quickstart.md."""
    def fail(msg):
        failures.append(f"[{scheme}] study: {msg}")

    single = next(i for i in STUDY_IDS if len(BY_ID[i]["answers"]) == 1 and BY_ID[i].get("pat"))
    multi = next(i for i in STUDY_IDS if len(BY_ID[i]["answers"]) > 1)
    study = {i: json.loads((ROOT / "public" / "study" / f"{i}.json").read_text(encoding="utf-8")) for i in (single, multi)}
    # 2. wrong answer with shuffled letters
    ctx, page, errors = await open_app(browser, scheme)
    q = BY_ID[single]
    if not await goto_question(page, single):
        fail(f"{single} not reached")
    wrong = next(k for k in range(len(q["options"])) if k not in q["answers"])
    order = await answer_with(page, q, [wrong])
    lt = lambda k: L[order.index(k)]  # noqa: E731
    await open_study(page)
    title = await page.text_content("#shT")
    if title != f"Spiegazione · {single}":
        fail(f"sheet title {title!r}")
    verdict = await page.text_content("#shB .sv")
    want_right = ", ".join(sorted(lt(k) for k in q["answers"]))
    if f"Hai scelto {lt(wrong)}" not in verdict or f"la risposta giusta è {want_right}" not in verdict:
        fail(f"wrong-answer verdict {verdict!r} (picked {lt(wrong)}, right {want_right})")
    s38 = await js(page, "(()=>{const d=document.querySelector('#shB details[data-s=\"3.8\"]');return d?{open:d.open,top:document.querySelector('#shB details[data-s=\"3\"]').open,hl:(d.querySelector('.hl')||{}).textContent||''}:null})()")
    if not s38 or not s38["open"] or not s38["top"]:
        fail(f"3.8 must be open on a wrong answer: {s38}")
    elif not s38["hl"].startswith(lt(wrong)):
        fail(f"3.8 highlights {s38['hl'][:20]!r}, expected option {lt(wrong)}")
    rows = await js(page, "[...document.querySelectorAll('#shB details[data-s=\"3.7\"] li')].map(li=>li.textContent)")
    want_no = study[single]["an"]["no"][str(wrong)]
    row = next((r for r in rows if r.startswith(lt(wrong) + " · ")), "")
    if want_no.split("}", 1)[-1].strip()[:30] not in row:
        fail(f"3.7: the text for option {lt(wrong)} is not next to its letter: {row[:80]!r}")
    if [r[0] for r in rows] != [L[i] for i in range(len(order))]:
        fail(f"3.7 rows not in session order: {[r[0] for r in rows]}")
    if await js(page, "/\\{\\d+\\}/.test(document.querySelector('#shB').textContent)"):
        fail("a placeholder {i} was not replaced")
    # T060: section 2 shows the diagram of the question's first pattern
    if not await diagram_ok(page, q["pat"][0]):
        fail(f"{single}: diagram of {q['pat'][0]} not loaded in section 2")
    # 5. layout with every section open
    await js(page, "document.querySelectorAll('#shB details').forEach(d=>d.open=true)")
    if await js(page, "document.documentElement.scrollWidth > 360"):
        fail("horizontal scroll of the page with every section open")
    small = await js(page, "[...document.querySelectorAll('#shB summary, #shB .str a')].map(e=>e.getBoundingClientRect().height).filter(h=>h<44).length")
    if small:
        fail(f"{small} summary or link element(s) below 44 px")
    if await js(page, "[...document.querySelectorAll('#shB .tw, #shB pre')].some(e=>e.getBoundingClientRect().right > 361)"):
        fail("a table or diagram box is wider than the screen")
    sects = await js(page, "[...document.querySelectorAll('#shB .st > details')].map(d=>d.dataset.s)")
    if sects != ["1", "2", "3", "5", "6", "7", "sum"]:
        fail(f"sections {sects}")
    await page.tap("#shX")
    if await js(page, "!document.activeElement || !document.activeElement.matches('[data-study]')"):
        fail("closing the sheet does not return the focus to the button")
    await ctx.close()
    # 3. right answer
    ctx, page, e2 = await open_app(browser, scheme)
    await goto_question(page, single)
    order = await answer_with(page, q, q["answers"])
    await open_study(page)
    verdict = await page.text_content("#shB .sv")
    if "risposta corretta" not in verdict:
        fail(f"right-answer verdict {verdict!r}")
    if await js(page, "document.querySelector('#shB details[data-s=\"3.8\"]').open"):
        fail("3.8 must be closed on a right answer")
    await ctx.close()
    # 4. multiple answer, one right and one wrong pick
    ctx, page, e3 = await open_app(browser, scheme)
    qm = BY_ID[multi]
    await goto_question(page, multi)
    w = next(k for k in range(len(qm["options"])) if k not in qm["answers"])
    order = await answer_with(page, qm, [qm["answers"][0], w])
    await open_study(page)
    verdict = await page.text_content("#shB .sv")
    if f"Scelte giuste: {L[order.index(qm['answers'][0])]}" not in verdict or f"Scelte sbagliate: {L[order.index(w)]}" not in verdict:
        fail(f"multiple-answer verdict {verdict!r}")
    await ctx.close()
    # 7. a question without explanation: no button, the mini-lesson stays.
    # Since T056 every question has one: then check that button and mini-lesson coexist.
    ctx, page, e4 = await open_app(browser, scheme)
    plain = next((x["id"] for x in BANK if x["id"] not in STUDY_IDS), None)
    probe = plain or STUDY_IDS[-1]
    await goto_question(page, probe)
    await answer_with(page, BY_ID[probe], BY_ID[probe]["answers"])
    has_btn = await js(page, "!!document.querySelector('#exp [data-study]')")
    if plain and has_btn:
        fail(f"{plain}: study button shown for a question without explanation")
    if not plain and not has_btn:
        fail(f"{probe}: study button missing")
    if not await js(page, "!!document.querySelector('#exp .ln')"):
        fail(f"{probe}: mini-lesson missing")
    failures.extend(f"[{scheme}] page error {x}" for x in errors + e2 + e3 + e4)
    await ctx.close()


async def offline(browser, failures):
    """Scenario 6 of quickstart.md (light theme only: the service worker does not depend on the theme)."""
    def fail(msg):
        failures.append(f"[offline] {msg}")

    a, b = STUDY_IDS[0], next(i for i in STUDY_IDS[1:] if BY_ID[i]["topic"] == BY_ID[STUDY_IDS[0]]["topic"])
    ctx, page, errors = await open_app(browser, "light")
    await page.evaluate("navigator.serviceWorker.ready")
    await page.reload()
    await page.wait_for_function("!document.querySelector('#goPrac').disabled && !!navigator.serviceWorker.controller")
    await goto_question(page, a)
    await answer_with(page, BY_ID[a], BY_ID[a]["answers"])
    await open_study(page)
    if not await js(page, "!!document.querySelector('#shB .st')"):
        fail(f"{a} not shown online")
    await ctx.set_offline(True)
    try:
        await page.reload()
        await page.wait_for_function("!document.querySelector('#goPrac').disabled", timeout=10000)
        await goto_question(page, a)
        await answer_with(page, BY_ID[a], BY_ID[a]["answers"])
        await open_study(page)
        if not await js(page, "!!document.querySelector('#shB .st')"):
            fail(f"{a}, opened online before, does not open offline")
        await page.tap("#shX")
        await page.reload()
        await page.wait_for_function("!document.querySelector('#goPrac').disabled", timeout=10000)
        await goto_question(page, b)
        await answer_with(page, BY_ID[b], BY_ID[b]["answers"])
        await open_study(page)
        msg = await page.text_content("#shB")
        if "Spiegazione non disponibile offline" not in msg:
            fail(f"{b}, never opened, offline message missing: {msg[:80]!r}")
    finally:
        await ctx.set_offline(False)
    failures.extend(f"[offline] page error {x}" for x in errors)
    await ctx.close()


async def exam_lock(browser, scheme, failures):
    """Scenario 8 of quickstart.md: not reachable during an exam, available in the review after hand-in."""
    def fail(msg):
        failures.append(f"[{scheme}] exam: {msg}")

    qid = STUDY_IDS[0]
    item = {"id": qid, "o": list(range(len(BY_ID[qid]["options"]))), "sel": [next(k for k in range(len(BY_ID[qid]["options"])) if k not in BY_ID[qid]["answers"])], "f": False, "ms": 0}
    seed = {"saa_ver": 2, "saa_exam": {"v": 1, "end": 4102444800000, "cur": 0, "k": "exam", "dur": 7800000, "items": [item]}}
    ctx, page, errors = await open_app(browser, scheme, seed)
    await page.wait_for_function("!document.querySelector('#goExam').disabled")
    if not await js(page, "!document.querySelector('#resume').classList.contains('hide')"):
        fail("seeded exam not offered for resume")
        await ctx.close()
        return
    await page.tap("#resGo")
    await page.wait_for_selector("#exam:not(.hide)")
    if await js(page, "!!document.querySelector('[data-study]')"):
        fail("study button reachable during an exam")
    await page.tap("#finish")
    await page.tap("#rvSubmit")
    await page.tap("#rvYes")
    await page.wait_for_selector("#res:not(.hide)")
    if not await js(page, f"!!document.querySelector('#rev [data-study=\"{qid}\"]')"):
        fail("study button missing in the review after hand-in")
    else:
        await page.tap(f"#rev [data-study='{qid}']")
        await page.wait_for_selector("#shB .st")
    failures.extend(f"[{scheme}] page error {x}" for x in errors)
    await ctx.close()


async def deleted_ids(browser, scheme, failures):
    """Scenario 9 of quickstart.md."""
    def fail(msg):
        failures.append(f"[{scheme}] deleted ids: {msg}")

    if DELETED in BY_ID:
        fail(f"{DELETED} is still in bank.json")
    keep = BANK[0]["id"]
    item = {"id": DELETED, "o": [0, 1, 2, 3], "sel": [], "f": False, "ms": 0}
    seed = {
        "saa_ver": 2,
        "saa_wrong": [DELETED, keep],
        "saa_q": {DELETED: {"n": 2, "c": 0, "f": 0, "r": 1, "d": "2026-12-01"},
                  keep: {"n": 1, "c": 0, "f": 0, "r": 1, "d": "2026-12-01"}},
        "saa_exam": {"v": 1, "end": 4102444800000, "cur": 0, "k": "exam", "dur": 7800000, "items": [item]},
    }
    ctx, page, errors = await open_app(browser, scheme, seed)
    if await js(page, "document.querySelector('#wrongN').textContent") != "1":
        fail("review counter must ignore the deleted id")
    if await js(page, "!document.querySelector('#resume').classList.contains('hide')"):
        fail("a saved exam with a deleted id is offered for resume")
    if await js(page, "localStorage.getItem('saa_exam')") is not None:
        fail("the saved exam with a deleted id is still stored")
    await page.tap("#goWrong")
    await page.wait_for_selector("#exam:not(.hide)")
    shown = await js(page, "document.querySelector('#qText').textContent")
    if shown != BY_ID[keep]["question"]:
        fail("review must propose only the existing question")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()


async def main():
    failures = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for scheme in ("light", "dark"):
            await classification(browser, scheme, failures)
            await study_sheet(browser, scheme, failures)
            await exam_lock(browser, scheme, failures)
            await deleted_ids(browser, scheme, failures)
        await offline(browser, failures)
        await browser.close()
    for f in failures:
        print("FAIL", f)
    print("OK" if not failures else f"{len(failures)} failure(s)")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    asyncio.run(main())
