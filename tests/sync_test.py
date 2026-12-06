#!/usr/bin/env python3
"""GitHub gist sync test (docs/specs/016-gist-sync.md). The GitHub REST API is simulated: no network, no token.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/sync_test.py
"""
import asyncio
import json
import sys
from pathlib import Path
from playwright.async_api import async_playwright

URL = "http://localhost:8791/index.html"
BANK = json.loads((Path(__file__).resolve().parent.parent / "public" / "bank.json").read_text(encoding="utf-8"))
IDS = [q["id"] for q in BANK]
TOKEN = "github_pat_TEST"
FILE = "saa-progress.json"
DESC = "SAA-C03 simulator progress (saa-c03-simulator)"


class FakeGitHub:
    """Minimal in-memory version of the gist endpoints used by the app."""

    def __init__(self):
        self.gists, self.calls, self.clock, self.fail = {}, [], 0, None

    def stamp(self):
        self.clock += 1
        return f"2026-12-06T10:{self.clock:02d}:00Z"

    def add(self, content, desc=DESC):
        gid = f"g{len(self.gists) + 1}"
        self.gists[gid] = {"id": gid, "description": desc, "public": False, "updated_at": self.stamp(),
                           "files": {FILE: {"filename": FILE, "content": content, "truncated": False}}}
        return self.gists[gid]

    async def handle(self, route):
        req = route.request
        path = req.url.split("api.github.com", 1)[1].split("?")[0]
        self.calls.append((req.method, path))
        cors = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "Authorization, Content-Type",
                "Access-Control-Allow-Methods": "GET, POST, PATCH"}
        if req.method == "OPTIONS":
            return await route.fulfill(status=204, headers=cors)
        if self.fail or req.headers.get("authorization") != f"Bearer {TOKEN}":
            return await route.fulfill(status=self.fail or 401, headers=cors, json={"message": "Bad credentials"})
        body = json.loads(req.post_data) if req.post_data else None
        if req.method == "GET" and path == "/gists":
            return await route.fulfill(headers=cors, json=list(self.gists.values()))
        if req.method == "POST" and path == "/gists":
            if body.get("public") is not False:
                return await route.fulfill(status=422, headers=cors, json={"message": "gist must be secret"})
            return await route.fulfill(status=201, headers=cors,
                                       json=self.add(body["files"][FILE]["content"], body["description"]))
        gid = path.rsplit("/", 1)[-1]
        if gid not in self.gists:
            return await route.fulfill(status=404, headers=cors, json={"message": "Not Found"})
        g = self.gists[gid]
        if req.method == "PATCH":
            g["files"][FILE]["content"] = body["files"][FILE]["content"]
            g["updated_at"] = self.stamp()
        return await route.fulfill(headers=cors, json=g)

    def data(self, gid):
        return json.loads(self.gists[gid]["files"][FILE]["content"])["data"]


def progress(wrong):
    return {"saa_ver": 2, "saa_wrong": wrong, "saa_topic": {BANK[0]["topic"]: {"c": 3, "n": 5}},
            "saa_hist": [{"t": "06/12 09:00", "m": "Esame", "c": 50, "n": 65, "s": 792}]}


def file_text(data):
    return json.dumps({"app": "saa-c03-simulator", "format": 1, "exported": "2026-12-06T09:30:00.000Z", "data": data})


async def open_page(browser, fake, errors, scheme="light", seed=None):
    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True,
                                    color_scheme=scheme, service_workers="block")
    await ctx.route("https://api.github.com/**", fake.handle)
    if seed:
        await ctx.add_init_script(
            "if(!sessionStorage.getItem('seeded')){sessionStorage.setItem('seeded','1');"
            + "".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(json.dumps(v))});" for k, v in seed.items())
            + "}")
    page = await ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#impBtn').disabled")
    return ctx, page


async def msg(page):
    await page.wait_for_function("!document.querySelector('#progMsg').textContent.startsWith('Collegamento')")
    return await page.evaluate("[document.querySelector('#progMsg').className, document.querySelector('#progMsg').textContent]")


async def ls(page, key):
    return await page.evaluate(f"JSON.parse(localStorage.getItem({json.dumps(key)}))")


async def run(failures, errors):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        fake = FakeGitHub()

        # 1. Wrong token: red message, nothing stored
        ctx, page = await open_page(browser, fake, errors, seed=progress([IDS[1], IDS[2]]))
        await page.fill("#ghTok", "github_pat_WRONG")
        await page.tap("#ghOn")
        cls, text = await msg(page)
        if "bad" not in cls or "token non valido" not in text:
            failures.append(f"wrong token: message {cls!r} {text!r}")
        if await ls(page, "saa_sync") is not None:
            failures.append("wrong token: saa_sync was stored")

        # 2. Connect with no gist yet: a secret gist is created with this browser's progress
        await page.fill("#ghTok", TOKEN)
        await page.tap("#ghOn")
        cls, text = await msg(page)
        cfg = await ls(page, "saa_sync")
        if "ok" not in cls or not cfg or cfg.get("gist") != "g1":
            failures.append(f"connect: {cls!r} {text!r} cfg={cfg}")
        elif fake.data("g1")["saa_wrong"] != [IDS[1], IDS[2]]:
            failures.append(f"connect: gist content {fake.data('g1')}")
        if TOKEN in fake.gists["g1"]["files"][FILE]["content"]:
            failures.append("connect: the token was written into the gist")
        if not await page.is_visible("#ghUp") or not await page.is_visible("#ghDown"):
            failures.append("connect: upload/download buttons not shown")

        # 3. Upload after a change, no conflict: PATCH with the new data
        await page.evaluate(f"localStorage.setItem('saa_wrong', JSON.stringify({json.dumps([IDS[5]])}))")
        await page.tap("#ghUp")
        cls, text = await msg(page)
        if "ok" not in cls or fake.data("g1")["saa_wrong"] != [IDS[5]]:
            failures.append(f"upload: {cls!r} {text!r} gist={fake.data('g1')['saa_wrong']}")
        if (await ls(page, "saa_sync"))["at"] != fake.gists["g1"]["updated_at"]:
            failures.append("upload: saa_sync.at not updated")

        # 4. Another device uploaded meanwhile: upload asks first; cancel keeps the gist
        fake.gists["g1"]["files"][FILE]["content"] = file_text(progress([IDS[7]]))
        fake.gists["g1"]["updated_at"] = fake.stamp()
        await page.tap("#ghUp")
        await page.wait_for_selector("#impConf:not(.hide) #uYes")
        await page.tap("#uNo")
        if fake.data("g1")["saa_wrong"] != [IDS[7]]:
            failures.append("conflict: cancel still overwrote the gist")

        # 5. Download: confirmation, then this browser's progress is replaced by the gist
        await page.tap("#ghDown")
        await page.wait_for_selector("#impConf:not(.hide) #iYes")
        conf = await page.text_content("#impConf")
        if "GitHub" not in conf or "sostituiti" not in conf:
            failures.append(f"download: confirmation text {conf!r}")
        await page.tap("#iYes")
        if await ls(page, "saa_wrong") != [IDS[7]]:
            failures.append(f"download: saa_wrong {await ls(page, 'saa_wrong')}")
        if await page.text_content("#wrongN") != "1":
            failures.append("download: home not refreshed")
        if (await ls(page, "saa_sync"))["at"] != fake.gists["g1"]["updated_at"]:
            failures.append("download: saa_sync.at not updated")

        # 6. After a download the next upload has no conflict prompt
        await page.tap("#ghUp")
        cls, text = await msg(page)
        if "ok" not in cls or await page.is_visible("#uYes"):
            failures.append(f"upload after download: {cls!r} {text!r}")

        # 7. The exported file never contains the token
        exported = await page.evaluate("(() => { const k = Object.keys(localStorage); return k; })()")
        async with page.expect_download() as dl:
            await page.tap("#expBtn")
        content = Path(await (await dl.value).path()).read_text(encoding="utf-8")
        if TOKEN in content or "saa_sync" in content:
            failures.append("export: the progress file contains the sync settings")
        if "saa_sync" not in exported:
            failures.append("export check: saa_sync missing before export")

        # 8. GitHub error (e.g. 500): red message, data unchanged
        before = await ls(page, "saa_wrong")
        fake.fail = 500
        await page.tap("#ghDown")
        cls, text = await msg(page)
        fake.fail = None
        if "bad" not in cls or await ls(page, "saa_wrong") != before:
            failures.append(f"github error: {cls!r} {text!r}")

        # 9. Disconnect removes the token from this browser
        await page.tap("#ghOff")
        if await ls(page, "saa_sync") is not None or not await page.is_visible("#ghTok"):
            failures.append("disconnect: token still stored or form not shown")
        await ctx.close()

        # 10. Second device, dark theme: connecting finds the existing gist and does not overwrite it
        ctx, page = await open_page(browser, fake, errors, scheme="dark", seed=progress([IDS[9]]))
        posts = sum(1 for m, _ in fake.calls if m == "POST")
        await page.fill("#ghTok", TOKEN)
        await page.tap("#ghOn")
        cls, text = await msg(page)
        if "Scarica da GitHub" not in text or (await ls(page, "saa_sync") or {}).get("gist") != "g1":
            failures.append(f"second device: {cls!r} {text!r}")
        if sum(1 for m, _ in fake.calls if m == "POST") != posts or fake.data("g1")["saa_wrong"] == [IDS[9]]:
            failures.append("second device: the existing gist was overwritten or a new one created")
        # The first upload from the new device asks before replacing the existing save
        await page.tap("#ghUp")
        await page.wait_for_selector("#impConf:not(.hide) #uYes")
        await page.tap("#uYes")
        cls, text = await msg(page)
        if "ok" not in cls or fake.data("g1")["saa_wrong"] != [IDS[9]]:
            failures.append(f"second device upload: {cls!r} {text!r}")
        for sel in ("#ghUp", "#ghDown", "#ghOff"):
            h = await page.evaluate(f"document.querySelector('{sel}').getBoundingClientRect().height")
            if h < 44:
                failures.append(f"{sel}: touch target {h}px < 44px")
        if await page.evaluate("document.documentElement.scrollWidth > window.innerWidth"):
            failures.append("horizontal scroll at 360px")
        await ctx.close()
        await browser.close()


async def main() -> int:
    failures, errors = [], []
    await run(failures, errors)
    failures += [f"page error: {e}" for e in errors]
    for f in failures:
        print("FAIL", f)
    print("OK" if not failures else f"{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
