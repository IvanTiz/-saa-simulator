#!/usr/bin/env python3
"""Study tracking test (docs/specs/018-study-tracking.md) on a 360 px phone, light and dark theme.

Checks: the exam picks unseen questions first; "Non sono sicuro" puts a right answer in the review
list and leaves after one more sure answer on another day; a wrong answer needs two; the home page
shows bank coverage and the first-answer score; the result shows the score on never-seen questions.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/study_test.py
"""
import asyncio
import json
import sys
from pathlib import Path
from playwright.async_api import async_playwright

from mapask import tap_next

URL = "http://localhost:8791/index.html"
BANK = json.loads((Path(__file__).resolve().parent.parent / "public" / "bank.json").read_text(encoding="utf-8"))
MIX = {1: 20, 2: 17, 3: 15, 4: 13}


async def js(page, expr):
    return await page.evaluate(expr)


async def open_app(browser, scheme, seed):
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


async def current(page):
    """Id, right options and one wrong option of the question on screen."""
    return await page.evaluate("""async () => {
        const b = await (await fetch('bank.json')).json();
        const q = b.find(x => x.question === document.querySelector('#qText').textContent);
        return [q.id, q.answers, [...Array(q.options.length).keys()].filter(k => !q.answers.includes(k))];
    }""")


async def answer(page, keys, unsure=False):
    if unsure:
        await page.tap("#flag")
    for k in keys:
        await page.tap(f'#opts .opt[data-k="{k}"]')
    await page.tap("#check")


async def state(page):
    return await js(page, "({w: JSON.parse(localStorage.getItem('saa_wrong')||'[]'), q: JSON.parse(localStorage.getItem('saa_q')||'{}')})")


async def run(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    # 1. Exam: with all but MIX[d] questions per domain already seen, it must pick exactly the unseen ones.
    unseen, seen = set(), {}
    for d, n in MIX.items():
        ids = [q["id"] for q in BANK if q["domain"] == d]
        unseen.update(ids[:n])
        for i in ids[n:]:
            seen[i] = {"n": 1, "c": 1, "f": 1, "r": 0, "d": ""}
    ctx, page, errors = await open_app(browser, scheme, {"saa_ver": 2, "saa_q": seen})
    cov = await page.text_content("#cov")
    if f"{len(seen)}/{len(BANK)}" not in cov or "Giuste al primo tentativo" not in cov:
        fail(f"home coverage text wrong: {cov!r}")
    await page.tap("#goExam")
    await page.wait_for_selector("#exam:not(.hide)")
    picked = set(i["id"] for i in await js(page, "JSON.parse(localStorage.getItem('saa_exam')).items"))
    if picked != unseen:
        fail(f"exam picked {len(picked - unseen)} already seen questions")
    if await js(page, "document.documentElement.scrollWidth > window.innerWidth"):
        fail("horizontal scroll on the home page or exam at 360 px")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()

    # 2. Practice: "Non sono sicuro" label, right answer with a doubt goes to the review list.
    ctx, page, errors = await open_app(browser, scheme, None)
    await page.tap("#goPrac")
    if (await page.text_content("#flag")).strip() != "Non sono sicuro":
        fail(f"practice flag label is {await page.text_content('#flag')!r}")
    h = await js(page, "document.querySelector('#flag').getBoundingClientRect().height")
    if h < 44:
        fail(f"#flag is {h:.0f}px high (< 44)")
    qid, right, wrong = await current(page)
    await answer(page, right, unsure=True)
    st = await state(page)
    if qid not in st["w"] or st["q"].get(qid, {}).get("r") != 1 or st["q"][qid].get("f") != 1:
        fail(f"right answer with a doubt: state {st['w']} {st['q'].get(qid)}")
    if not await js(page, "document.querySelector('#flag').disabled"):
        fail("flag still active after Verifica in practice")
    # Next question: wrong answer.
    await tap_next(page)
    qid2, right2, wrong2 = await current(page)
    await answer(page, wrong2[:len(right2)])
    st = await state(page)
    if qid2 not in st["w"] or st["q"][qid2] != {"n": 1, "c": 0, "f": 0, "r": 0, "d": ""}:
        fail(f"wrong answer: state {st['q'].get(qid2)}")
    # Result: both questions were new, so no separate "mai viste prima" score (it would be the same).
    await page.tap("#finish")
    await page.tap("#cYes")
    sd = await page.text_content("#sd")
    if "2 corrette su 2" in sd or "mai viste" in sd:
        fail(f"result summary wrong: {sd!r}")

    # 3. Spaced review: the doubtful one leaves after one sure answer on another day; the wrong one needs two.
    async def review_all(day_shift):
        if day_shift:
            await js(page, "(() => {const q = JSON.parse(localStorage.getItem('saa_q')); for (const k in q) if (q[k].d) q[k].d = '2000-01-01';"
                           "localStorage.setItem('saa_q', JSON.stringify(q))})()")
        await page.goto(URL)
        await page.wait_for_function("!document.querySelector('#goPrac').disabled")
        await page.tap("#goWrong")
        n = int((await page.text_content("#qpos")).split("/")[1])
        for i in range(n):
            _, r, _ = await current(page)
            await answer(page, r)
            if i < n - 1:
                await tap_next(page)
        await page.tap("#finish")
        await page.tap("#cYes")
        return (await state(page))["w"]

    w = await review_all(False)  # same day: the doubtful one cannot progress, the wrong one gets r=1
    if sorted(w) != sorted([qid, qid2]):
        fail(f"same-day review: saa_wrong={w}")
    w = await review_all(True)   # another day: both leave (doubtful r 1->2, wrong r 1->2)
    if w:
        fail(f"next-day review: saa_wrong={w}, expected []")
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    cov = await page.text_content("#cov")
    if "2/" not in cov or "1/2" not in cov:
        fail(f"home coverage after practice: {cov!r}")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()

    # 4. Result shows the score on never-seen questions when the session mixes seen and new ones.
    first = BANK[0]["id"]
    ctx, page, errors = await open_app(browser, scheme, {"saa_ver": 2, "saa_q": {
        q["id"]: {"n": 1, "c": 1, "f": 1, "r": 0, "d": ""} for q in BANK if q["topic"] == BANK[0]["topic"] and q["id"] != first}})
    await js(page, f"document.querySelector('#pTop').value = {json.dumps(BANK[0]['topic'])}")
    await page.select_option("#pN", "10")  # the unseen question comes first in the pick, then the order is shuffled
    await page.tap("#goPrac")
    for i in range(10):
        _, r, _ = await current(page)
        await answer(page, r)
        if i < 9:
            await tap_next(page)
    await page.tap("#finish")
    await page.tap("#cYes")
    sd = await page.text_content("#sd")
    if "mai viste prima: 1/1" not in sd:
        fail(f"result without the never-seen score: {sd!r}")
    hist = await js(page, "JSON.parse(localStorage.getItem('saa_hist'))[0]")
    if hist.get("u") != [1, 1]:
        fail(f"history entry without u=[1,1]: {hist}")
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
