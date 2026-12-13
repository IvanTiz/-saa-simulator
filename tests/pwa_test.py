#!/usr/bin/env python3
"""PWA test (docs/specs/008-pwa.md): manifest and icons, service worker, offline use, fresh data online.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/pwa_test.py
"""
import asyncio
import json
import struct
import sys
from pathlib import Path
from playwright.async_api import async_playwright

BASE = "http://localhost:8791/"
ROOT = Path(__file__).resolve().parent.parent
BANK_SIZE = len(json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8")))


def png_size(data: bytes):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


async def main() -> int:
    failures = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
        page = await ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))

        # 1. Manifest and icons
        resp = await ctx.request.get(BASE + "manifest.json")
        manifest = await resp.json() if resp.ok else {}
        for key, value in {"short_name": "SAA-C03", "display": "standalone", "start_url": "./", "theme_color": "#1240e0"}.items():
            if manifest.get(key) != value:
                failures.append(f"manifest {key} = {manifest.get(key)!r}, expected {value!r}")
        sizes = {i["sizes"] for i in manifest.get("icons", [])}
        if not {"192x192", "512x512"} <= sizes:
            failures.append(f"manifest icons {sizes}: need 192x192 and 512x512")
        if not any(i.get("purpose") == "maskable" for i in manifest.get("icons", [])):
            failures.append("manifest has no maskable icon")
        for icon in manifest.get("icons", []):
            r = await ctx.request.get(BASE + icon["src"])
            got = png_size(await r.body()) if r.ok else None
            if got is None or "%dx%d" % got != icon["sizes"]:
                failures.append(f"icon {icon['src']}: {got} vs {icon['sizes']}")

        # 2. Service worker installs and controls the page
        await page.goto(BASE)
        await page.wait_for_function("!document.querySelector('#goPrac').disabled")
        ready = await page.evaluate("""() => Promise.race([
            navigator.serviceWorker.ready.then(() => true),
            new Promise(r => setTimeout(() => r(false), 10000))])""")
        if not ready:
            failures.append("service worker not registered or not ready within 10 s")
        await page.reload()
        await page.wait_for_function("!document.querySelector('#goPrac').disabled")
        if not await page.evaluate("!!navigator.serviceWorker.controller"):
            failures.append("service worker does not control the page after reload")

        # 2b. The app files split out of index.html (spec 015) are in the offline cache
        missing = await page.evaluate("""async () => {
            const keys = await caches.keys(); const c = await caches.open(keys[0]); const out = [];
            for (const f of ['index.html', 'styles.css', 'app.js', 'diagrams.js', 'learn.js', 'study.js', 'labs.js', 'learn.json', 'guide.json', 'study/index.json', 'credits.txt'])
                if (!(await c.match(f))) out.push(f);
            return out;
        }""")
        if missing:
            failures.append(f"not in the offline cache: {missing}")
        names = await page.evaluate("caches.keys()")
        if "saa-v8" not in names:  # spec 027: study.js and study/index.json joined the shell
            failures.append(f"cache saa-v8 missing, found {names}")

        # 3. Online, fresh data wins over a stale cached copy (network-first)
        await page.evaluate("""async () => {
            const keys = await caches.keys();
            const c = await caches.open(keys[0]);
            await c.put('bank.json', new Response('[]', {headers: {'Content-Type': 'application/json'}}));
        }""")
        await page.reload()
        await page.wait_for_function("!document.querySelector('#goPrac').disabled", timeout=10000)
        cached = await page.evaluate("""async () => {
            const keys = await caches.keys(); const c = await caches.open(keys[0]);
            const r = await c.match('bank.json'); return r ? (await r.json()).length : -1;
        }""")
        if cached != BANK_SIZE:
            failures.append(f"online reload did not refresh the cached bank: {cached} questions, expected {BANK_SIZE}")

        # 4. Offline: reload, start a practice session, see a question
        await ctx.set_offline(True)
        try:
            await page.reload()
            await page.wait_for_function("!document.querySelector('#goPrac').disabled", timeout=10000)
            await page.tap("#goPrac")
            text = await page.evaluate("document.querySelector('#qText')?.textContent || ''")
            if len(text.split()) < 20:
                failures.append("offline: no question shown after starting practice")
            opts = await page.evaluate("document.querySelectorAll('#opts .opt').length")
            if opts < 4:
                failures.append(f"offline: {opts} options shown")
        except Exception as e:  # noqa: BLE001 - report any offline failure
            failures.append(f"offline: app did not load ({e.__class__.__name__})")
        finally:
            await ctx.set_offline(False)

        failures += [f"page error: {e}" for e in errors]
        await browser.close()
    for f in failures:
        print("FAIL", f)
    print("OK" if not failures else f"{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
