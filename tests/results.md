# Automated test results

Target: local copy · 2026-12-06 01:59 · 25/25 passed · 35 s

| ID | Test | Covers | Result | Evidence |
| --- | --- | --- | --- | --- |
| TC-01 | Home first screen shows title, photo and intro without scrolling (1366×768) | AC-01, FR-01 | Pass | vertical centres {'title': 190, 'photo': 337, 'intro': 436}, JS errors: 0 |
| TC-02 | Switching EN → ҚАЗ on Projects keeps the page and sets html lang | AC-02, FR-02, FR-03 | Pass | url=projects.html?lang=kk, lang=kk, h1=ЖОБАЛАРЫМ |
| TC-03 | Chosen language (RU) is remembered on the next page without ?lang | AC-03, FR-04 | Pass | lang=ru, РУС aria-pressed=true |
| TC-04 | Main menu on every page links to all 5 pages and marks the current one | FR-12, NFR-02 | Pass | all 25 links present, current page marked |
| TC-05 | Education page shows KBTU, SITE, major, year, school and 6 subjects | AC-04, FR-05, FR-06 | Pass | subjects=6, missing=[] |
| TC-06 | Project GitHub links open in a new tab with rel=noopener | AC-05, FR-07, NFR-05 | Pass | ['https://github.com/bekbossynminsiz/Project', 'https://github.com/imcringeabl/student-marketplace'] |
| TC-07 | No horizontal scroll at 360/375/768/1366/1920 px, all pages × 3 languages (90 checks) | AC-06, NFR-01 | Pass | 0 overflows |
| TC-08 | Mobile menu opens with the button, shows 5 pages, closes with Esc (375 px) | AC-07, FR-12 | Pass | hidden before=True, aria-expanded=true, links=5, closed by Esc=True |
| TC-09 | Tab reaches skip link, menu and language buttons with a visible focus outline | AC-08, NFR-03 | Pass | tab order: ['Skip to content', 'Minsiz', 'Home', 'Education', 'Projects', 'Beyond code', 'Contact', 'ҚАЗ', 'РУС', 'ENG']; without outline: [] |
| TC-10 | Every image has alt text, translated into kk and ru | AC-09, NFR-03 | Pass | 10 images × 3 languages; problems: none |
| TC-11 | Beyond code page shows achievements, hobby gallery, books and music | AC-10, FR-08, FR-09 | Pass | gallery photos=3, missing=[] |
| TC-12 | Contact links work; no phone number or 12-digit IIN anywhere | AC-11, FR-11, NFR-04 | Pass | links=['https://github.com/bekbossynminsiz', 'https://t.me/mns1z', 'mailto:m_bekbossyn@kbtu.kz']; pages with phone/IIN pattern: none |
| TC-13 | 404 page shows a message and a link back to Home | AC-12, FR-13 | Pass | text='Мұндай бет жоқ немесе ол көшірілген.', link=/index.html?lang=kk |
| TC-14 | Every text key used in HTML exists in all three dictionaries | T5, NFR-07 | Pass | keys used=131, dictionary sizes={'kk': 166, 'ru': 166, 'en': 166}, missing={'kk': [], 'ru': [], 'en': []} |
| TC-15 | All internal links, scripts, styles and images exist | Definition of done | Pass | broken: none |
| TC-16 | Pages declare UTF-8 and render Kazakh letters | NFR-09, T5 | Pass | charset declared=True, Kazakh letters found: ІіҒғҚқңүұӘәӨө |
| TC-17 | Page title and meta description change with the language | T5 (page metadata) | Pass | titles=['Бекбосын Мінсіз — ҚБТУ «Ақпараттық жүйелер» студенті', 'Бекбосын Мінсіз — студентка «Информационных систем» в КБТУ', 'Bekbossyn Minsiz — Information Systems student at KBTU'] |
| TC-18 | Site works without JavaScript (English) and when storage is blocked; fonts blocked → fallback fonts | NFR-05, graceful failure | Pass | no-JS English visible=True, blocked storage still switches language=True |
| TC-19 | Text colour contrast is at least 4.5:1 (WCAG AA) | NFR-03 | Pass | {'body text on cream': 13.32, 'muted text on cream': 6.72, 'burgundy links on cream': 7.46, 'cream on espresso': 13.32, 'rose on espresso': 8.64, 'muted on blush': 6.33, 'footer muted on footer bg': 7.09, 'song text on espresso': 10.76} |
| TC-20 | Each page (without CDN fonts) weighs under 1.5 MB; images ≤ 300 KB | NFR-06 | Pass | KB per page: {'index.html': 210, 'education.html': 88, 'projects.html': 297, 'activities.html': 569, 'contact.html': 88} |
| TC-21 | English text written in the HTML equals lang/en.js (no drift) | NFR-07, review R-06 | Pass | differences: none |
| TC-22 | Header and footer identical on all pages; exactly one current-page link | Maintainability, review R-09 | Pass | identical=True, one aria-current per page=True |
| TC-23 | Focus outline on the dark header is rose (8.6:1); every page has a CSP; no inline styles | NFR-03, NFR-05, review R-01/R-04 | Pass | outline colour=rgb(217, 179, 176), CSP on all pages=True, inline styles absent=True, JS errors=0 |
| TC-24 | Without JavaScript the menu stays visible on a 375 px phone | FR-12, review R-08 | Pass | visible links=5, scrollWidth=375 |
| TC-25 | Clicking a book or record opens an info card; Esc closes it and focus returns; text follows the language | FR-09, NFR-03 | Pass | opened=True, title=Halsey, sub='американская певица и автор песен · род. в 1994', Esc closed=True, focus back on=a4, kk subtitle='Джейн Остин · 1813 · әдет-ғұрып романы' |
