#!/usr/bin/env python3
"""Flashcard test (docs/specs/021-flashcards.md) on a 360 px phone, light and dark theme.

Checks: home card and counts; a round of 20 cards with the cards to review first; flip by tap
shows answer, source and the two buttons (44 px); boxes saved in saa_cards; end screen with
"Ripeti le N da rivedere" that repeats only those; topic filter from the review atlas;
no horizontal scroll.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/flashcard_test.py
"""
import asyncio
import json
import sys
from pathlib import Path
from playwright.async_api import async_playwright

URL = "http://localhost:8791/index.html"
CARDS = json.loads((Path(__file__).resolve().parent.parent / "public" / "cards.json").read_text(encoding="utf-8"))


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
    await page.wait_for_function("!document.querySelector('#goFc').disabled")
    return ctx, page, errors


async def front_id(page):
    front = await page.text_content("#fcFront")
    return next(c["id"] for c in CARDS if c["front"] == front)


async def run(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    # Three cards marked "to review" must come first in the round.
    review = [CARDS[5]["id"], CARDS[40]["id"], CARDS[90]["id"]]
    ctx, page, errors = await open_app(browser, scheme, {"saa_ver": 2, "saa_cards": {i: 0 for i in review}})
    info = await page.text_content("#fcInfo")
    if f"{len(CARDS)} carte" not in info or "3 da rivedere" not in info:
        fail(f"home info: {info!r}")
    await page.tap("#goFc")
    if await page.text_content("#fcPos") != "1/20":
        fail(f"round size: {await page.text_content('#fcPos')!r}")
    seen, missed = [], []
    for i in range(20):
        cid = await front_id(page)
        seen.append(cid)
        if await js(page, "!document.querySelector('#fcBack').classList.contains('hide')"):
            fail("answer visible before the flip")
        await page.tap("#fcCard")
        if (await page.text_content("#fcBack")) != next(c["back"] for c in CARDS if c["id"] == cid):
            fail(f"{cid}: wrong back after the flip")
        if i == 0:
            for sel in ("#fcYes", "#fcNo", "#fcSrc a"):
                h = await js(page, f"document.querySelector('{sel}').getBoundingClientRect().height")
                if h < 44:
                    fail(f"{sel}: {h:.0f}px high (< 44)")
            if await js(page, "document.documentElement.scrollWidth > window.innerWidth"):
                fail("horizontal scroll at 360 px")
        if i < 2:
            missed.append(cid)
            await page.tap("#fcNo")
        else:
            await page.tap("#fcYes")
    if set(review) - set(seen):
        fail(f"cards to review not in the round: {set(review) - set(seen)}")
    boxes = await js(page, "JSON.parse(localStorage.getItem('saa_cards'))")
    if any(boxes.get(c) != 0 for c in missed) or any(boxes.get(c) not in (1,) for c in seen if c not in missed):
        fail(f"boxes after the round: {[(c, boxes.get(c)) for c in seen]}")
    end = await page.text_content("#fcEnd")
    if "Sapute 18 su 20" not in end or "Ripeti le 2 da rivedere" not in end:
        fail(f"end screen: {end!r}")
    await page.tap("#fcAgain")
    if await page.text_content("#fcPos") != "1/2":
        fail(f"repeat round size: {await page.text_content('#fcPos')!r}")
    again = []
    for _ in range(2):
        again.append(await front_id(page))
        await page.tap("#fcCard")
        await page.tap("#fcYes")
    if sorted(again) != sorted(missed):
        fail(f"repeat round shows {again}, expected {missed}")
    await page.tap("#fcHome")
    if await js(page, "document.querySelector('#home').classList.contains('hide')"):
        fail("Torna alla home does not show the home page")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()

    # Topic filter from the review atlas.
    ctx, page, errors = await open_app(browser, scheme, None)
    topic = CARDS[0]["topic"]
    n = sum(c["topic"] == topic for c in CARDS)
    await page.tap('#tabs button[data-v="atlas"]')
    await page.tap(f'[data-fc="{topic}"]')
    if await page.text_content("#fcPos") != f"1/{min(20, n)}":
        fail(f"topic round size: {await page.text_content('#fcPos')!r}, expected 1/{min(20, n)}")
    cid = await front_id(page)
    if next(c["topic"] for c in CARDS if c["id"] == cid) != topic:
        fail("topic round shows a card of another topic")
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
