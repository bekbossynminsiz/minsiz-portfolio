"""
Automated acceptance tests for the personal website (TSIS #01, T6).

Usage:
    pip install playwright            # once
    python3 tests/run_tests.py                    # tests the local copy (starts a local server)
    python3 tests/run_tests.py https://minsiz.freedev.app   # tests the deployed site

Writes tests/results.md and tests/results.json. Each test is mapped to an acceptance criterion (AC) or requirement.
"""
import asyncio
import functools
import http.server
import json
import pathlib
import re
import socketserver
import sys
import threading
import time

from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ["index.html", "education.html", "projects.html", "activities.html", "contact.html"]
LANGS = ["kk", "ru", "en"]
results = []


def record(tid, title, covers, passed, evidence):
    results.append({"id": tid, "title": title, "covers": covers, "result": "Pass" if passed else "Fail", "evidence": evidence})
    print(f"{tid} {'PASS' if passed else 'FAIL'} — {title}: {evidence}")


def start_server():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=str(ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}"


async def open_page(browser, url, width=1366, height=900, **kw):
    ctx = await browser.new_context(viewport={"width": width, "height": height}, **kw)
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    # Fonts come from a CDN; do not let a missing network slow the tests down.
    await page.route(re.compile(r"cdn\.jsdelivr\.net"), lambda r: r.abort())
    await page.goto(url, wait_until="domcontentloaded")
    await page.wait_for_timeout(150)
    return ctx, page, errors


async def main(base):
    deployed = base.startswith("https://")
    async with async_playwright() as p:
        b = await p.chromium.launch()

        # TC-01 first screen (AC-01)
        ctx, pg, err = await open_page(b, f"{base}/index.html?lang=en", 1366, 768)
        boxes = {}
        for name, sel in [("title", "h1"), ("photo", ".hero-photo img"), ("intro", ".hero-intro")]:
            bb = await pg.locator(sel).bounding_box()
            boxes[name] = round(bb["y"] + bb["height"] * 0.5)
        ok = all(v < 768 for v in boxes.values()) and not err
        record("TC-01", "Home first screen shows title, photo and intro without scrolling (1366×768)", "AC-01, FR-01", ok, f"vertical centres {boxes}, JS errors: {len(err)}")
        await ctx.close()

        # TC-02 language switch keeps the page (AC-02)
        ctx, pg, err = await open_page(b, f"{base}/projects.html?lang=en")
        await pg.click('button[data-set-lang="kk"]')
        lang = await pg.evaluate("document.documentElement.lang")
        h1 = (await pg.locator("h1").inner_text()).strip()
        ok = lang == "kk" and "projects.html" in pg.url and "lang=kk" in pg.url and h1.upper() == "ЖОБАЛАРЫМ"
        record("TC-02", "Switching EN → ҚАЗ on Projects keeps the page and sets html lang", "AC-02, FR-02, FR-03", ok, f"url={pg.url.split('/')[-1]}, lang={lang}, h1={h1}")

        # TC-03 language remembered (AC-03)
        await pg.click('button[data-set-lang="ru"]')
        await pg.goto(f"{base}/education.html", wait_until="domcontentloaded")
        await pg.wait_for_timeout(150)
        lang = await pg.evaluate("document.documentElement.lang")
        pressed = await pg.get_attribute('button[data-set-lang="ru"]', "aria-pressed")
        record("TC-03", "Chosen language (RU) is remembered on the next page without ?lang", "AC-03, FR-04", lang == "ru" and pressed == "true", f"lang={lang}, РУС aria-pressed={pressed}")
        await ctx.close()

        # TC-04 navigation from every page (FR-12, NFR-02)
        ctx, pg, err = await open_page(b, f"{base}/index.html?lang=en")
        bad = []
        for src in PAGES:
            await pg.goto(f"{base}/{src}?lang=en", wait_until="domcontentloaded")
            cur = await pg.get_attribute('#site-nav a[aria-current="page"]', "href")
            if cur is None or not cur.startswith(src):
                bad.append(f"{src}: aria-current={cur}")
            for dst in PAGES:
                href = await pg.get_attribute(f'#site-nav a[href^="{dst}"]', "href")
                if not href:
                    bad.append(f"{src}→{dst} missing")
        record("TC-04", "Main menu on every page links to all 5 pages and marks the current one", "FR-12, NFR-02", not bad, "all 25 links present, current page marked" if not bad else "; ".join(bad))
        await ctx.close()

        # TC-05 education content (AC-04)
        ctx, pg, err = await open_page(b, f"{base}/education.html?lang=en")
        text = await pg.evaluate("document.querySelector('main').textContent")
        need = ["Kazakh-British Technical University", "School of Information Technology and Engineering", "Information Systems", "3rd year", "School No. 48, Taraz"]
        subjects = await pg.locator(".numbered li").count()
        missing = [n for n in need if n not in text]
        record("TC-05", "Education page shows KBTU, SITE, major, year, school and 6 subjects", "AC-04, FR-05, FR-06", not missing and subjects == 6, f"subjects={subjects}, missing={missing}")
        await ctx.close()

        # TC-06 project links (AC-05)
        ctx, pg, err = await open_page(b, f"{base}/projects.html?lang=en")
        links = await pg.eval_on_selector_all('main a[href*="github.com"]', "els => els.map(e => [e.href, e.target, e.rel])")
        ok = len(links) == 2 and all(t == "_blank" and "noopener" in r for _, t, r in links)
        record("TC-06", "Project GitHub links open in a new tab with rel=noopener", "AC-05, FR-07, NFR-05", ok, f"{[l[0] for l in links]}")
        await ctx.close()

        # TC-07 responsive, no horizontal scroll (AC-06, NFR-01)
        over = []
        for w in [360, 375, 768, 1366, 1920]:
            for lang in LANGS:
                for page_ in PAGES + ["404.html"]:
                    ctx, pg, err = await open_page(b, f"{base}/{page_}?lang={lang}", w, 800)
                    sw = await pg.evaluate("document.documentElement.scrollWidth")
                    if sw > w:
                        over.append(f"{page_} {lang} {w}px → {sw}px")
                    await ctx.close()
        record("TC-07", "No horizontal scroll at 360/375/768/1366/1920 px, all pages × 3 languages (90 checks)", "AC-06, NFR-01", not over, "0 overflows" if not over else "; ".join(over))

        # TC-08 mobile menu (AC-07)
        ctx, pg, err = await open_page(b, f"{base}/index.html?lang=ru", 375, 800)
        hidden_before = not await pg.locator("#site-nav").is_visible()
        await pg.click(".menu-toggle")
        exp = await pg.get_attribute(".menu-toggle", "aria-expanded")
        visible_links = await pg.locator("#site-nav a:visible").count()
        await pg.keyboard.press("Escape")
        closed = not await pg.locator("#site-nav").is_visible()
        ok = hidden_before and exp == "true" and visible_links == 5 and closed
        record("TC-08", "Mobile menu opens with the button, shows 5 pages, closes with Esc (375 px)", "AC-07, FR-12", ok, f"hidden before={hidden_before}, aria-expanded={exp}, links={visible_links}, closed by Esc={closed}")
        await ctx.close()

        # TC-09 keyboard focus (AC-08)
        ctx, pg, err = await open_page(b, f"{base}/index.html?lang=en")
        seen, no_outline = [], []
        for _ in range(12):
            await pg.keyboard.press("Tab")
            info = await pg.evaluate("""() => { const e = document.activeElement; const s = getComputedStyle(e);
                return [e.tagName, (e.textContent||'').trim().slice(0,20), s.outlineStyle, s.outlineWidth]; }""")
            seen.append(info[1] or info[0])
            if info[2] == "none" or info[3] == "0px":
                no_outline.append(info[1])
        ok = seen[0].startswith("Skip") and "ENG" in seen and not no_outline
        record("TC-09", "Tab reaches skip link, menu and language buttons with a visible focus outline", "AC-08, NFR-03", ok, f"tab order: {seen[:10]}; without outline: {no_outline}")
        await ctx.close()

        # TC-10 alt texts translated (AC-09)
        problems, count = [], 0
        for page_ in PAGES:
            alts = {}
            for lang in LANGS:
                ctx, pg, err = await open_page(b, f"{base}/{page_}?lang={lang}")
                alts[lang] = await pg.eval_on_selector_all("img", "els => els.map(e => e.getAttribute('alt'))")
                await ctx.close()
            for i, en in enumerate(alts["en"]):
                count += 1
                if not en or not alts["kk"][i] or not alts["ru"][i]:
                    problems.append(f"{page_} img {i} empty alt")
                elif alts["kk"][i] == en or alts["ru"][i] == en:
                    problems.append(f"{page_} img {i} not translated")
        record("TC-10", "Every image has alt text, translated into kk and ru", "AC-09, NFR-03", not problems, f"{count} images × 3 languages; problems: {problems or 'none'}")

        # TC-11 activities content (AC-10)
        ctx, pg, err = await open_page(b, f"{base}/activities.html?lang=en")
        text = await pg.evaluate("document.querySelector('main').textContent")
        need = ["1st place", "Mentor for first-year students", "Jana Tolqyn", "All Your Perfects", "Pride and Prejudice", "Olivia Rodrigo", "Lana Del Rey", "Chase Atlantic", "Halsey"]
        gallery = await pg.locator(".gallery img").count()
        missing = [n for n in need if n not in text]
        record("TC-11", "Beyond code page shows achievements, hobby gallery, books and music", "AC-10, FR-08, FR-09", not missing and gallery == 3, f"gallery photos={gallery}, missing={missing}")
        await ctx.close()

        # TC-12 contact + no private data (AC-11, NFR-04)
        ctx, pg, err = await open_page(b, f"{base}/contact.html?lang=en")
        hrefs = await pg.eval_on_selector_all(".contact-links a", "els => els.map(e => e.getAttribute('href'))")
        phone_hits = []
        for page_ in PAGES + ["404.html"]:
            html = (ROOT / page_).read_text(encoding="utf-8") if not deployed else await (await pg.goto(f"{base}/{page_}")).text()
            if re.search(r"(\+7|8)[\s\-(]*7\d{2}[\s\-)]*\d{3}[\s\-]*\d{2}[\s\-]*\d{2}", html) or re.search(r"\b\d{12}\b", html):
                phone_hits.append(page_)
        ok = hrefs == ["https://github.com/bekbossynminsiz", "https://t.me/mns1z", "mailto:m_bekbossyn@kbtu.kz"] and not phone_hits
        record("TC-12", "Contact links work; no phone number or 12-digit IIN anywhere", "AC-11, FR-11, NFR-04", ok, f"links={hrefs}; pages with phone/IIN pattern: {phone_hits or 'none'}")
        await ctx.close()

        # TC-13 404 page (AC-12)
        if deployed:
            ctx, pg, err = await open_page(b, f"{base}/no-such-page-123")
            resp_status = "see network"
        else:
            ctx, pg, err = await open_page(b, f"{base}/404.html?lang=kk")
        home = await pg.get_attribute(".nf a.btn", "href")
        txt = (await pg.locator(".nf h1").inner_text()).strip()
        record("TC-13", "404 page shows a message and a link back to Home", "AC-12, FR-13", bool(home and home.lstrip("/").startswith("index.html")) and len(txt) > 5, f"text='{txt}', link={home}")
        await ctx.close()

        # TC-14 translation completeness (NFR-07, T5)
        keys_html = set()
        for page_ in PAGES + ["404.html"]:
            keys_html |= set(re.findall(r'data-i18n(?:-alt|-aria)?="([^"]+)"', (ROOT / page_).read_text(encoding="utf-8")))
        ctx, pg, err = await open_page(b, f"{base}/index.html")
        dicts = await pg.evaluate("Object.fromEntries(Object.entries(window.I18N).map(([k,v]) => [k, Object.keys(v)]))")
        miss = {l: sorted(keys_html - set(dicts[l])) for l in LANGS}
        sizes = {l: len(dicts[l]) for l in LANGS}
        ok = all(not v for v in miss.values()) and len(set(sizes.values())) == 1
        record("TC-14", "Every text key used in HTML exists in all three dictionaries", "T5, NFR-07", ok, f"keys used={len(keys_html)}, dictionary sizes={sizes}, missing={miss}")
        await ctx.close()

        # TC-15 links and assets resolve
        broken = []
        for page_ in PAGES + ["404.html"]:
            html = (ROOT / page_).read_text(encoding="utf-8")
            for ref in re.findall(r'(?:href|src)="([^"#:]+?)(?:\?[^"]*)?"', html):
                if not (ROOT / ref.lstrip("/")).exists():
                    broken.append(f"{page_}: {ref}")
        record("TC-15", "All internal links, scripts, styles and images exist", "Definition of done", not broken, f"broken: {broken or 'none'}")

        # TC-16 UTF-8 and Kazakh letters
        enc_ok = all('<meta charset="UTF-8">' in (ROOT / p_).read_text(encoding="utf-8") for p_ in PAGES)
        ctx, pg, err = await open_page(b, f"{base}/index.html?lang=kk")
        body = await pg.inner_text("body")
        kz = sorted(set(c for c in body if c in "әғқңөұүһіӘҒҚҢӨҰҮҺІ"))
        record("TC-16", "Pages declare UTF-8 and render Kazakh letters", "NFR-09, T5", enc_ok and len(kz) >= 6, f"charset declared={enc_ok}, Kazakh letters found: {''.join(kz)}")

        # TC-17 metadata translated
        titles = {}
        for lang in LANGS:
            await pg.click(f'button[data-set-lang="{lang}"]')
            titles[lang] = (await pg.title(), await pg.get_attribute('meta[name="description"]', "content"))
        ok = len({t[0] for t in titles.values()}) == 3 and len({t[1] for t in titles.values()}) == 3
        record("TC-17", "Page title and meta description change with the language", "T5 (page metadata)", ok, f"titles={[t[0] for t in titles.values()]}")
        await ctx.close()

        # TC-18 graceful failure
        ctx = await b.new_context(java_script_enabled=False)
        pg = await ctx.new_page()
        await pg.route(re.compile(r"cdn\.jsdelivr\.net"), lambda r: r.abort())
        await pg.goto(f"{base}/index.html", wait_until="domcontentloaded")
        nojs = "Hi, I'm Minsiz." in await pg.inner_text("main")
        await ctx.close()
        ctx = await b.new_context()
        await ctx.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked')}})")
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.route(re.compile(r"cdn\.jsdelivr\.net"), lambda r: r.abort())
        await pg.goto(f"{base}/index.html?lang=ru", wait_until="domcontentloaded")
        await pg.wait_for_timeout(150)
        await pg.click('button[data-set-lang="kk"]')
        storage_ok = (await pg.evaluate("document.documentElement.lang")) == "kk" and not errs
        await ctx.close()
        record("TC-18", "Site works without JavaScript (English) and when storage is blocked; fonts blocked → fallback fonts", "NFR-05, graceful failure", nojs and storage_ok, f"no-JS English visible={nojs}, blocked storage still switches language={storage_ok}")

        # TC-19 colour contrast of main text pairs
        def lum(h):
            h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
            c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
            return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        def ratio(a, b_):
            la, lb = sorted([lum(a), lum(b_)], reverse=True); return round((la + 0.05) / (lb + 0.05), 2)
        pairs = {"body text on cream": ("#2a1c16", "#efe6da"), "muted text on cream": ("#5e4a40", "#efe6da"),
                 "burgundy links on cream": ("#7a2e3a", "#efe6da"), "cream on espresso": ("#efe6da", "#2a1c16"),
                 "rose on espresso": ("#d9b3b0", "#2a1c16"), "muted on blush": ("#5e4a40", "#f1dcdc"),
                 "footer muted on footer bg": ("#5e4a40", "#f4ece2"), "song text on espresso": ("#dccfc0", "#2a1c16")}
        rs = {k: ratio(*v) for k, v in pairs.items()}
        record("TC-19", "Text colour contrast is at least 4.5:1 (WCAG AA)", "NFR-03", all(v >= 4.5 for v in rs.values()), f"{rs}")

        # TC-20 page weight
        weights = {}
        for page_ in PAGES:
            html = (ROOT / page_).read_text(encoding="utf-8")
            files = [page_, "css/style.css", "js/app.js", "lang/en.js", "lang/ru.js", "lang/kk.js"] + re.findall(r'src="(img/[^"]+)"', html)
            weights[page_] = round(sum((ROOT / f).stat().st_size for f in set(files)) / 1024)
        record("TC-20", "Each page (without CDN fonts) weighs under 1.5 MB; images ≤ 300 KB", "NFR-06", all(v < 1536 for v in weights.values()) and all(f.stat().st_size <= 300 * 1024 for f in (ROOT / "img").glob("*")), f"KB per page: {weights}")

        # TC-21 English fallback text in HTML equals lang/en.js (review finding R-06)
        ctx, pg, err = await open_page(b, f"{base}/index.html")
        en = await pg.evaluate("window.I18N.en")
        await ctx.close()
        drift = []
        import html as _h
        for page_ in PAGES + ["404.html"]:
            src = (ROOT / page_).read_text(encoding="utf-8")
            for tag, key, txt in re.findall(r'<(\w+)\b[^>]*\bdata-i18n="([^"]+)"[^>]*>([^<]*)</\1>', src):
                if key in en and _h.unescape(txt).strip() != en[key].strip():
                    drift.append(f"{page_}:{key}")
        record("TC-21", "English text written in the HTML equals lang/en.js (no drift)", "NFR-07, review R-06", not drift, f"differences: {drift or 'none'}")

        # TC-22 shared header/footer identical; aria-current matches the page (review finding R-09)
        def shell(t):
            h = re.search(r"<header.*?</header>", t, re.S).group(0)
            f_ = re.search(r"<footer.*?</footer>", t, re.S).group(0)
            return re.sub(r' aria-current="page"', "", h), re.sub(r'f-pages-\w+', "f-pages", f_)
        shells = {p_: shell((ROOT / p_).read_text(encoding="utf-8")) for p_ in PAGES}
        same = len({v for v in shells.values()}) == 1
        cur_ok = all(len(re.findall(r'aria-current="page"', (ROOT / p_).read_text(encoding="utf-8"))) == 1 for p_ in PAGES)
        record("TC-22", "Header and footer identical on all pages; exactly one current-page link", "Maintainability, review R-09", same and cur_ok, f"identical={same}, one aria-current per page={cur_ok}")

        # TC-23 focus visible on dark header + CSP present (review findings R-01, R-04)
        ctx, pg, err = await open_page(b, f"{base}/index.html?lang=en")
        await pg.focus('button[data-set-lang="kk"]')
        await pg.keyboard.press("Tab")
        col = await pg.evaluate("getComputedStyle(document.activeElement).outlineColor")
        csp = all("Content-Security-Policy" in (ROOT / p_).read_text(encoding="utf-8") for p_ in PAGES + ["404.html"])
        no_inline_style = not any('style="' in (ROOT / p_).read_text(encoding="utf-8") for p_ in PAGES + ["404.html"])
        ok = col in ("rgb(217, 179, 176)",) and csp and no_inline_style and not err
        record("TC-23", "Focus outline on the dark header is rose (8.6:1); every page has a CSP; no inline styles", "NFR-03, NFR-05, review R-01/R-04", ok, f"outline colour={col}, CSP on all pages={csp}, inline styles absent={no_inline_style}, JS errors={len(err)}")
        await ctx.close()

        # TC-24 menu usable without JavaScript on mobile (review finding R-08)
        ctx = await b.new_context(java_script_enabled=False, viewport={"width": 375, "height": 800})
        pg = await ctx.new_page()
        await pg.route(re.compile(r"cdn\.jsdelivr\.net"), lambda r: r.abort())
        await pg.goto(f"{base}/index.html", wait_until="domcontentloaded")
        vis = await pg.locator("#site-nav a:visible").count()
        sw = await pg.evaluate("document.documentElement.scrollWidth")
        await ctx.close()
        record("TC-24", "Without JavaScript the menu stays visible on a 375 px phone", "FR-12, review R-08", vis == 5 and sw <= 375, f"visible links={vis}, scrollWidth={sw}")

        # TC-25 book/artist info dialog (FR-09)
        ctx, pg, err = await open_page(b, f"{base}/activities.html?lang=ru", 390, 844)
        await pg.click('[data-info="a4"]')
        opened = await pg.evaluate("document.getElementById('info-dialog').open")
        title = await pg.text_content("#info-title")
        sub = await pg.text_content("#info-sub")
        await pg.keyboard.press("Escape")
        closed = not await pg.evaluate("document.getElementById('info-dialog').open")
        back = await pg.evaluate("document.activeElement.getAttribute('data-info')")
        await pg.click('[data-info="b2"]')
        await pg.click('#info-dialog [data-close]')
        await pg.click('button[data-set-lang="kk"]')
        await pg.click('[data-info="b2"]')
        kk_title = await pg.text_content("#info-sub")
        await pg.wait_for_timeout(500)
        sw = await pg.evaluate("document.documentElement.scrollWidth")
        await pg.screenshot(path=str(ROOT / "tests" / "dialog-mobile.png"))
        ok = opened and title == "Halsey" and "1994" in sub and closed and back == "a4" and "Джейн Остин" in kk_title and not err and sw <= 390
        record("TC-25", "Clicking a book or record opens an info card; Esc closes it and focus returns; text follows the language", "FR-09, NFR-03", ok, f"opened={opened}, title={title}, sub='{sub}', Esc closed={closed}, focus back on={back}, kk subtitle='{kk_title}'")
        await ctx.close()

        await b.close()


if __name__ == "__main__":
    target = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else None
    httpd = None
    if not target:
        httpd, target = start_server()
    t0 = time.time()
    asyncio.run(main(target))
    if httpd:
        httpd.shutdown()
    passed = sum(r["result"] == "Pass" for r in results)
    out = pathlib.Path(__file__).parent
    (out / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [f"# Automated test results\n", f"Target: {target if target.startswith('https') else 'local copy'} · {time.strftime('%Y-%m-%d %H:%M')} · {passed}/{len(results)} passed · {round(time.time()-t0)} s\n",
             "| ID | Test | Covers | Result | Evidence |", "| --- | --- | --- | --- | --- |"]
    lines += [f"| {r['id']} | {r['title']} | {r['covers']} | {r['result']} | {r['evidence'].replace('|', '/')} |" for r in results]
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{passed}/{len(results)} passed")
