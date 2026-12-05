/*
 * Language switching, mobile menu and reveal animations.
 * Texts live in lang/*.js; HTML holds English as the no-JavaScript fallback.
 */
(function () {
  "use strict";

  var SUPPORTED = ["kk", "ru", "en"];
  var STORAGE_KEY = "site-lang";
  var dicts = window.I18N || {};

  function safeGet() {
    try { return window.localStorage.getItem(STORAGE_KEY); } catch (e) { return null; }
  }
  function safeSet(value) {
    try { window.localStorage.setItem(STORAGE_KEY, value); } catch (e) { /* storage blocked: URL parameter still works */ }
  }

  // Order: ?lang= in the URL, saved choice, browser language, English.
  function detectLang() {
    var fromUrl = new URLSearchParams(window.location.search).get("lang");
    if (SUPPORTED.indexOf(fromUrl) !== -1) return fromUrl;
    var saved = safeGet();
    if (SUPPORTED.indexOf(saved) !== -1) return saved;
    var browser = (navigator.language || "en").slice(0, 2).toLowerCase();
    return SUPPORTED.indexOf(browser) !== -1 ? browser : "en";
  }

  function t(dict, key) {
    if (dict && Object.prototype.hasOwnProperty.call(dict, key)) return dict[key];
    return dicts.en && dicts.en[key] !== undefined ? dicts.en[key] : null;
  }

  function apply(lang) {
    var dict = dicts[lang] || dicts.en;
    var page = document.body.getAttribute("data-page");
    document.documentElement.lang = lang;

    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var value = t(dict, el.getAttribute("data-i18n"));
      if (value !== null) el.textContent = value;
    });
    document.querySelectorAll("[data-i18n-alt]").forEach(function (el) {
      var value = t(dict, el.getAttribute("data-i18n-alt"));
      if (value !== null) el.setAttribute("alt", value);
    });
    document.querySelectorAll("[data-i18n-aria]").forEach(function (el) {
      var value = t(dict, el.getAttribute("data-i18n-aria"));
      if (value !== null) el.setAttribute("aria-label", value);
    });

    var title = t(dict, page + ".meta.title");
    if (title) document.title = title;
    var desc = t(dict, page + ".meta.desc");
    var meta = document.querySelector('meta[name="description"]');
    if (desc && meta) meta.setAttribute("content", desc);

    // Language buttons show which one is active.
    document.querySelectorAll("[data-set-lang]").forEach(function (btn) {
      btn.setAttribute("aria-pressed", btn.getAttribute("data-set-lang") === lang ? "true" : "false");
    });

    // Internal links carry the language, so it survives even when storage is blocked.
    document.querySelectorAll("a[data-internal]").forEach(function (a) {
      var base = a.getAttribute("href").split("?")[0];
      a.setAttribute("href", base + "?lang=" + lang);
    });
  }

  function setLang(lang) {
    if (SUPPORTED.indexOf(lang) === -1) return;
    safeSet(lang);
    apply(lang);
    try {
      var url = new URL(window.location.href);
      url.searchParams.set("lang", lang);
      window.history.replaceState(null, "", url.toString());
    } catch (e) { /* older browser: page still switches */ }
  }

  function initMenu() {
    var toggle = document.querySelector(".menu-toggle");
    var nav = document.getElementById("site-nav");
    if (!toggle || !nav) return;
    toggle.addEventListener("click", function () {
      var open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", open ? "false" : "true");
      nav.classList.toggle("is-open", !open);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("is-open")) {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.focus();
      }
    });
  }

  function initReveal() {
    var items = document.querySelectorAll(".reveal");
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce || !("IntersectionObserver" in window)) {
      items.forEach(function (el) { el.classList.add("is-visible"); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    items.forEach(function (el) { io.observe(el); });
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.documentElement.classList.add("js");
    document.querySelectorAll("[data-set-lang]").forEach(function (btn) {
      btn.addEventListener("click", function () { setLang(btn.getAttribute("data-set-lang")); });
    });
    apply(detectLang());
    initMenu();
    initReveal();
  });
})();
