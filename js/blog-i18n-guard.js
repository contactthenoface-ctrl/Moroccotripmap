(function () {
  if (window.__mtmBlogI18nGuardV2) return;
  window.__mtmBlogI18nGuardV2 = true;

  var LANGS = ["ar", "fr", "en", "es"];

  function detectLang() {
    var m = location.pathname.match(/\/(ar|fr|en|es)\//);
    if (m) return m[1];
    var hl = (document.documentElement.lang || "en").toLowerCase().slice(0, 2);
    return LANGS.indexOf(hl) !== -1 ? hl : "en";
  }

  var LABELS = {
    ar: { kicker: "أدلة المدينة نفسها", titlePrefix: "مقالات وأدلة أخرى — ", cta: "اقرأ الدليل", azilal: "دليل أزيلال" },
    fr: { kicker: "GUIDES DE LA MÊME VILLE", titlePrefix: "Plus d’articles et guides — ", cta: "Lire le guide", azilal: "Guide d’Azilal" },
    es: { kicker: "GUÍAS DE LA MISMA CIUDAD", titlePrefix: "Más artículos y guías — ", cta: "Leer guía", azilal: "Guía de Azilal" },
    en: { kicker: "SAME CITY GUIDES", titlePrefix: "More articles & guides — ", cta: "Read Guide", azilal: "Azilal Travel Guide" }
  };

  function targetUrlFor(lang) {
    var p = location.pathname;
    if (/\/(ar|fr|en|es)\//.test(p)) return p.replace(/\/(ar|fr|en|es)\//, "/" + lang + "/");
    var bm = p.match(/\/blog\/([^/]+)$/);
    if (bm) return (lang === "en" ? "/blog/" : "/" + lang + "/blog/") + bm[1];
    return null;
  }

  function applyAll() {
    var lang = detectLang();
    var L = LABELS[lang] || LABELS.en;

    document.querySelectorAll('footer a[href*="azilal"], footer [data-i18n*="azilal"]').forEach(function (el) {
      if (lang !== "en" && el.textContent.trim() !== L.azilal) el.textContent = L.azilal;
    });

    var kicker = document.getElementById("mtm-rel-kicker");
    if (kicker && lang !== "en") kicker.textContent = L.kicker;

    var title = document.getElementById("mtm-rel-title");
    if (title && lang !== "en") {
      var parts = title.textContent.split("—");
      if (parts.length > 1) title.textContent = L.titlePrefix + parts.slice(1).join("—").trim();
    }

    var grid = document.getElementById("mtm-rel-grid");
    if (grid && lang === "ar") {
      grid.querySelectorAll("h3, p, a").forEach(function (el) {
        var t = el.textContent.trim();
        if (t && /^[A-Za-z0-9\s\-—:.,'"()?!]+$/.test(t)) el.setAttribute("dir", "ltr");
      });
    }

    if (typeof DATA === "object" && DATA && (DATA[lang] || DATA.en)) {
      var d = DATA[lang] || DATA.en;
      var fh = document.getElementById("ft-ch-faq-heading");
      if (fh && d.faq_heading) fh.textContent = d.faq_heading;
      var list = document.getElementById("ft-ch-faq-list");
      if (list && Array.isArray(d.faqs)) {
        var cards = list.querySelectorAll("[data-focus-card]");
        d.faqs.forEach(function (item, i) {
          var card = cards[i];
          if (!card) return;
          var btn = card.querySelector("[data-focus-toggle]");
          var p = card.querySelector("[data-focus-panel] p");
          if (btn && item.q) { btn.textContent = item.q; btn.setAttribute("dir", "auto"); }
          if (p && item.a) { p.textContent = item.a; p.setAttribute("dir", "auto"); }
        });
      }
    }
  }

  document.addEventListener("click", function (e) {
    var langBtn = e.target.closest("#lang-menu-button");
    if (langBtn) {
      var dd = document.getElementById("lang-menu-dropdown");
      if (dd) { e.preventDefault(); e.stopPropagation(); dd.classList.toggle("hidden"); }
      return;
    }

    var opt = e.target.closest("#lang-menu-dropdown [data-lang], #lang-menu-dropdown [onclick*='switchLanguage']");
    if (opt) {
      var targetLang = (opt.getAttribute("data-lang") || "").toLowerCase();
      if (!targetLang) {
        var mm = (opt.getAttribute("onclick") || "").match(/switchLanguage\(['"]([a-z]{2})['"]\)/i);
        if (mm) targetLang = mm[1].toLowerCase();
      }
      var nextUrl = LANGS.indexOf(targetLang) !== -1 ? targetUrlFor(targetLang) : null;
      if (nextUrl && nextUrl !== location.pathname) {
        e.preventDefault();
        e.stopPropagation();
        location.href = nextUrl + location.search + location.hash;
      }
      return;
    }

    if (!e.target.closest("#lang-menu-container")) {
      var dd2 = document.getElementById("lang-menu-dropdown");
      if (dd2) dd2.classList.add("hidden");
    }
  }, true);

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", applyAll);
  } else {
    applyAll();
  }
  setTimeout(applyAll, 400);
})();
