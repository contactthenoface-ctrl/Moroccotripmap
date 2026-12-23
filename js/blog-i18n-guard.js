(function () {
  if (window.__mtmBlogI18nGuard) return;
  window.__mtmBlogI18nGuard = true;

  function detectLang() {
    var m = location.pathname.match(/\/(ar|fr|en|es)\//);
    if (m) return m[1];
    var hl = (document.documentElement.lang || "en").toLowerCase().slice(0, 2);
    return ["ar", "fr", "en", "es"].indexOf(hl) !== -1 ? hl : "en";
  }

  var LABELS = {
    ar: {
      kicker: "أدلة المدينة نفسها",
      titlePrefix: "مقالات وأدلة أخرى — ",
      cta: "اقرأ الدليل",
      azilal: "دليل أزيلال"
    },
    fr: {
      kicker: "GUIDES DE LA MÊME VILLE",
      titlePrefix: "Plus d’articles et guides — ",
      cta: "Lire le guide",
      azilal: "Guide d’Azilal"
    },
    es: {
      kicker: "GUÍAS DE LA MISMA CIUDAD",
      titlePrefix: "Más artículos y guías — ",
      cta: "Leer guía",
      azilal: "Guía de Azilal"
    },
    en: {
      kicker: "SAME CITY GUIDES",
      titlePrefix: "More articles & guides — ",
      cta: "Read Guide",
      azilal: "Azilal Travel Guide"
    }
  };

  function applyGuards() {
    var lang = detectLang();
    var L = LABELS[lang] || LABELS.en;

    // 1. Footer Azilal
    document.querySelectorAll('[data-i18n="azilal_page.footer_link"]').forEach(function (el) {
      if (/azilal travel guide/i.test(el.textContent) && lang !== "en") {
        el.textContent = L.azilal;
      }
    });

    // 2. En-tete articles lies
    var kicker = document.getElementById("mtm-rel-kicker");
    if (kicker && lang !== "en") kicker.textContent = L.kicker;

    var title = document.getElementById("mtm-rel-title");
    if (title && lang !== "en") {
      var parts = title.textContent.split("—");
      if (parts.length > 1) {
        title.textContent = L.titlePrefix + parts.slice(1).join("—").trim();
      }
    }

    // 3. Direction RTL/LTR propre sur FAQ et cartes
    if (lang === "ar") {
      document.querySelectorAll("#ft-ch-faq-list [data-focus-toggle], #ft-ch-faq-list [data-focus-panel]").forEach(function (el) {
        el.setAttribute("dir", "auto");
      });
    }
  }

  // 4. Fallback menu langue (ouverture + redirection si switchLanguage ne change pas la langue)
  document.addEventListener("click", function (e) {
    var option = e.target.closest("#lang-menu-dropdown [data-lang], #lang-menu-dropdown [onclick*='switchLanguage']");
    if (!option) return;
    var targetLang = option.getAttribute("data-lang");
    if (!targetLang) {
      var oc = option.getAttribute("onclick") || "";
      var mm = oc.match(/switchLanguage\(['"]([a-z]{2})['"]\)/i);
      if (mm) targetLang = mm[1].toLowerCase();
    }
    if (!targetLang || ["ar", "fr", "en", "es"].indexOf(targetLang) === -1) return;

    var currentPath = location.pathname;
    var newPath = currentPath.match(/\/(ar|fr|en|es)\//)
      ? currentPath.replace(/\/(ar|fr|en|es)\//, "/" + targetLang + "/")
      : currentPath;

    setTimeout(function () {
      if (location.pathname === currentPath && newPath !== currentPath) {
        location.href = newPath + location.search + location.hash;
      }
    }, 250);
  });

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", applyGuards);
  } else {
    applyGuards();
  }
})();
