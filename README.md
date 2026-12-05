# Minsiz — personal website (TSIS #01, Software Engineering)

Trilingual (Kazakh / Russian / English) personal website of **Bekbossyn Minsiz**, 3rd-year Information Systems student at KBTU (SITE). Built through a documented vibe-coding workflow for Software Engineering TSIS #01.

- **Public URL:** https://minsiz.freedev.app *(fill in after deployment)*
- **Hosting:** InfinityFree, free subdomain, HTTPS
- **Stack:** static HTML5, CSS3, vanilla JavaScript. No build step, no framework, no backend, no database.

## Structure

```
index.html          Home: intro, photo, facts, about me, future plans
education.html      KBTU, School No. 48 Taraz, completed subjects
projects.html       MovieList, Student Marketplace
activities.html     Olympiad, mentoring, volunteering, hobbies gallery
contact.html        GitHub, Telegram, privacy statement
404.html            Custom "page not found" page (used by .htaccess)
css/style.css       All styles (design tokens at the top)
js/app.js           Language switching, mobile menu, reveal animations
lang/en.js          English texts
lang/ru.js          Russian texts
lang/kk.js          Kazakh texts
img/                Optimised photos (EXIF removed, bystanders cropped or blurred)
docs/               Requirements, diagrams, prompts and test evidence
.htaccess           HTTPS redirect, UTF-8, 404 page, security headers
```

## How language switching works

1. Every translatable element has `data-i18n="key"` (or `data-i18n-alt` for image alt text).
2. `js/app.js` picks the language in this order: `?lang=` in the URL, the saved choice in `localStorage`, the browser language, English.
3. It replaces texts from `lang/<code>.js`, sets `<html lang>`, the page `<title>` and `<meta name="description">`, and adds `?lang=` to internal links.
4. Without JavaScript the site still works in English (the HTML contains English text).

To add a text: add the same key to all three files in `lang/`, then put `data-i18n="key"` on the element.

## Run locally

Open `index.html` in a browser. No server or install is needed. Optional local server:

```
python3 -m http.server 8000
```

## Deploy

Upload all files (including `.htaccess`) into `htdocs/` on InfinityFree via File Manager or FTP. Then open the `https://` address and check every page in all three languages.

## Credits and licences

- Fonts: Oswald, Cormorant Garamond, Great Vibes, IBM Plex Mono, Inter, served by Fontsource via jsDelivr, SIL Open Font License 1.1.
- GitHub and Telegram icons: simplified brand marks drawn as inline SVG, used only to link to the profiles.
- Illustrations (desk scene, book covers, vinyl records, ornaments): drawn for this site in SVG/CSS; they are not the original book covers or album art.
- Photos: own photos by Bekbossyn Minsiz. Student Marketplace screenshots show seed test data. Movie posters in MovieList screenshots come from TMDB and belong to their rights holders.
- Code: written with an AI coding assistant (Claude), reviewed and edited by the author. Released under the MIT licence (see `LICENSE`); photos and personal texts are **not** covered by the MIT licence.
