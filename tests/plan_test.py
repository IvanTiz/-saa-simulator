#!/usr/bin/env python3
"""Study method test (docs/specs/025-mit-repo-import.md, User Story 5) on a 360 px phone, light and dark theme.

Checks, with saa_date seeded at today + 60, 14, 5, 1 and 0 days: the path line; the plan in Mattina /
Pomeriggio / Sera with no new topics in the last 48 hours; plan buttons open their mode; the checklist of
the right period (none at 60 days) saved in saa_check and kept after a reload; the 85% target over the
last 3 exams/sprints (83% not reached, 88% reached, fewer than 3 = "x/3"); 44 px targets; no horizontal scroll.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/plan_test.py
"""
import asyncio
import datetime as dt
import json
import sys
from playwright.async_api import async_playwright

URL = "http://localhost:8791/index.html"
TODAY = dt.date.today()
PATHS = {60: "completo", 14: "fast", 5: "ultra-fast", 1: "ripasso leggero", 0: "giorno dell'esame"}
PERIOD = {60: None, 14: "2 settimane prima", 5: "1 settimana prima", 1: "Giorno prima", 0: "Giorno dell'esame"}


def iso(days):
    return (TODAY + dt.timedelta(days=days)).isoformat()


def hist(pcts):
    return [{"t": f"0{i + 1}/11 20:00", "m": "Esame", "c": p, "n": 100, "s": 700} for i, p in enumerate(pcts)]


async def open_app(browser, scheme, seed):
    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True, color_scheme=scheme)
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    await ctx.add_init_script(
        "if(!sessionStorage.getItem('seeded')){sessionStorage.setItem('seeded','1');"
        + "".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(json.dumps(v))});" for k, v in seed.items()) + "}")
    # learn.json arrives after the bank, as on the published site over a phone connection.
    async def slow_learn(route):
        await asyncio.sleep(1.0)
        await route.continue_()
    await page.route("**/learn.json", slow_learn)
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    return ctx, page, errors


async def js(page, expr):
    return await page.evaluate(expr)


async def run(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    for days, name in PATHS.items():
        ctx, page, errors = await open_app(browser, scheme, {"saa_ver": 2, "saa_date": iso(days)})
        path = await page.text_content("#rdPath")
        if path != f"Percorso: {name}":
            fail(f"{days} days: path {path!r}")
        slots = await js(page, "[...document.querySelectorAll('#rdPlan h4')].map(h=>h.textContent)")
        if days > 2 and slots != ["Mattina", "Pomeriggio", "Sera"]:
            fail(f"{days} days: slots {slots}")
        if days > 1:  # the glossary item appears once learn.json arrives, with no navigation (published-site timing)
            try:
                await page.wait_for_selector("#rdPlan [data-act='gl']", timeout=5000)
            except Exception:
                fail(f"{days} days: glossary item missing on first load")
        acts = await js(page, "[...document.querySelectorAll('#rdPlan [data-act]')].map(b=>b.dataset.act)")
        if days <= 2 and any(a.startswith(("lesson:", "prac:", "lab:")) for a in acts):
            fail(f"{days} days: new topics in the last 48 hours {acts}")
        # Spec 028 (2026-12-16): no topic proposals; an exam is always in the plan (final exam in the last 7 days).
        if any(a.startswith(("lesson:", "lab:", "task:")) or (a.startswith("prac:") and a != "prac:") for a in acts):
            fail(f"{days} days: topic proposed in the plan {acts}")
        want = "final" if 0 <= days <= 7 else "exam"
        if want not in acts:
            fail(f"{days} days: no {want} item in the plan {acts}")
        dom = await js(page, "[...document.querySelectorAll('#rdDom [data-act]')].map(b=>b.dataset.act)")
        if dom != ["dom:1", "dom:2", "dom:3", "dom:4"]:
            fail(f"{days} days: domain card {dom}")
        small = await js(page, "[...document.querySelectorAll('#ready [data-act], #ready [data-ck]')].filter(b=>b.getBoundingClientRect().height<44).length")
        if small:
            fail(f"{days} days: {small} plan/checklist targets under 44 px")
        per = PERIOD[days]
        head = await js(page, "document.querySelector('#rdCheck')?.previousElementSibling.textContent||null")
        if per is None and head is not None:
            fail(f"{days} days: unexpected checklist {head!r}")
        if per is not None and head != f"Checklist · {per}":
            fail(f"{days} days: checklist {head!r}")
        if await js(page, "document.documentElement.scrollWidth > 360"):
            fail(f"{days} days: horizontal scroll")
        failures.extend(f"[{scheme}] page error {e}" for e in errors)
        await ctx.close()

    # Checklist: tick an item, saved in saa_check and kept after a reload; tick again to clear it.
    ctx, page, errors = await open_app(browser, scheme, {"saa_ver": 2, "saa_date": iso(10)})
    first = page.locator("#rdCheck [data-ck]").first
    key = await first.get_attribute("data-ck")
    await first.tap()
    if await js(page, "JSON.parse(localStorage.getItem('saa_check'))") != {key: True}:
        fail("checklist tick not saved")
    await page.reload()
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    if await page.locator(f"#rdCheck [data-ck='{key}']").get_attribute("aria-checked") != "true":
        fail("checklist tick lost after reload")
    await page.locator(f"#rdCheck [data-ck='{key}']").tap()
    if await js(page, "JSON.parse(localStorage.getItem('saa_check'))") != {}:
        fail("checklist untick not saved")
    # Plan buttons open their mode.
    await page.tap("#rdPlan [data-act='prac:']")
    if await js(page, "document.querySelector('#exam').classList.contains('hide')"):
        fail("plan: practice did not start")
    await page.tap("#quit")
    await page.tap("#rdDom [data-act='dom:3']")
    if await js(page, "document.querySelector('#exam').classList.contains('hide')"):
        fail("domain card: practice did not start")
    await page.tap("#quit")
    if await js(page, "!!document.querySelector(\"#rdPlan [data-act='fc']\")"):
        fail("plan: flashcards still offered")
    await page.tap("#rdPlan [data-act='gl']")
    if await js(page, "document.querySelector('#gl').classList.contains('hide')"):
        fail("plan: glossary did not open")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()

    # 85% target over the last 3 exams/sprints.
    for pcts, ok, shown in (([90, 80, 80], False, "83%"), ([90, 88, 86], True, "88%"), ([90, 90], False, "2/3")):
        ctx, page, errors = await open_app(browser, scheme, {"saa_ver": 2, "saa_hist": hist(pcts)})
        row = await js(page, "[...document.querySelectorAll('#rdChecks li')].find(l=>l.textContent.includes('85% nelle ultime 3'))?.outerHTML||''")
        if not row:
            fail("85% target missing")
        elif ('class="y"' in row) != ok or shown not in row:
            fail(f"85% target with {pcts}: {row}")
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
