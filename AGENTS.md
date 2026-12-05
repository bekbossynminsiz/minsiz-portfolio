# AGENTS.md — instructions for AI coding agents

## Scope
Static trilingual personal website for Bekbossyn Minsiz (KBTU, Information Systems). Pages: Home, Education, Projects, Beyond code (activities), Contact, 404. No backend, no database, no login, no forms.

## Commands
- Preview: open `index.html`, or run `python3 -m http.server 8000` and open http://localhost:8000
- Deploy: upload everything (incl. `.htaccess`) into `htdocs/` on InfinityFree
- There is no build step and no package install.

## Conventions
- Semantic HTML5: one `<h1>` per page, `<header>`, `<nav>`, `<main id="main">`, `<footer>`.
- Every visible text has a `data-i18n` key; the key must exist in **all three** files `lang/en.js`, `lang/ru.js`, `lang/kk.js`.
- Every `<img>` has `width`, `height`, `alt` and `data-i18n-alt`; non-hero images use `loading="lazy"`.
- Internal links carry `data-internal` so the language is kept.
- Colours, fonts and spacing come from CSS variables in `css/style.css`. No inline colours.
- Animations must respect `prefers-reduced-motion`.
- Files are UTF-8. Kazakh letters ә ғ қ ң ө ұ ү һ і must render.

## Must not
- Do not invent facts about the author (awards, jobs, grades, skills). Only use facts in `docs/requirements.md` / the report.
- Do not add phone numbers, addresses, grades, ID numbers, emails or documents.
- Do not add trackers, analytics, cookies, contact forms or secrets/API keys.
- Do not add npm packages or frameworks.

## Acceptance criteria
See AC-01 … AC-12 in the report (T1). Key checks: language switch keeps the page and sets `html lang`; no horizontal scroll at 375 px; all links and language buttons keyboard-focusable with visible focus; all images have alt text in the current language; site served over HTTPS; 404 page links home.
