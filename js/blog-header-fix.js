(function () {
  if (window.__mtmBlogHeaderFix) return;
  window.__mtmBlogHeaderFix = true;
  var LANGS = ["ar", "fr", "en", "es"];

  function detectBasePrefix() {
    var m = location.pathname.match(/^(.*?)(?:\/(ar|fr|en|es))?\/blog\//);
    return m ? (m[1] || "") : "";
  }

  function targetUrl(lang) {
    var p = location.pathname;
    if (/\/(ar|fr|en|es)\/blog\//.test(p)) {
      return p.replace(/\/(ar|fr|en|es)\/blog\//, "/" + lang + "/blog/");
    }
    var m = p.match(/^(.*)\/blog\/([^/]+)$/);
    if (!m) return null;
    var root = m[1] || "";
    return root + (lang === "en" ? "/blog/" : "/" + lang + "/blog/") + m[2];
  }

  function currentLangFromPath() {
    var m = location.pathname.match(/\/(ar|fr|en|es)\/blog\//);
    return m ? m[1] : "en";
  }

  document.addEventListener("click", function (e) {
    var langBtn = e.target.closest("#lang-menu-button");
    if (langBtn) {
      var dd = document.getElementById("lang-menu-dropdown");
      if (dd) {
        e.preventDefault();
        dd.classList.toggle("hidden");
      }
      return;
    }

    var opt = e.target.closest(
      "#lang-menu-dropdown [data-lang], #lang-menu-dropdown [onclick*='switchLanguage'], #lang-menu-dropdown button, #lang-menu-dropdown a"
    );
    if (opt) {
      var lang = (opt.getAttribute("data-lang") || "").toLowerCase();
      if (!lang) {
        var oc = opt.getAttribute("onclick") || "";
        var mm = oc.match(/switchLanguage\(['"]([a-z]{2})['"]\)/i);
        if (mm) lang = mm[1].toLowerCase();
      }
      if (!lang) {
        var t = (opt.textContent || "").trim().toLowerCase().slice(0, 2);
        if (LANGS.indexOf(t) !== -1) lang = t;
      }
      if (LANGS.indexOf(lang) === -1) return;

      var next = targetUrl(lang);
      if (!next || next === location.pathname) return;

      // Si switchLanguage natif existe et change la langue, on le laisse faire ; sinon fallback direct
      var beforeLang = currentLangFromPath();
      e.preventDefault();
      try {
        if (typeof window.switchLanguage === "function") {
          window.switchLanguage(lang);
        }
      } catch (_) {}

      setTimeout(function () {
        if (location.pathname !== next && currentLangFromPath() === beforeLang) {
          location.href = next + location.search + location.hash;
        }
      }, 180);
      return;
    }

    var catBtn = e.target.closest('[onclick*="toggleMobileCategories"], [data-mobile-categories-toggle], #mobile-categories-button');
    if (catBtn) {
      var cdd = document.getElementById("mobile-categories-dropdown");
      if (cdd) {
        e.preventDefault();
        cdd.classList.toggle("hidden");
      }
      return;
    }

    if (!e.target.closest("#lang-menu-container")) {
      var ddOut = document.getElementById("lang-menu-dropdown");
      if (ddOut) ddOut.classList.add("hidden");
    }
  });

  // Expose un fallback global si un onclick="switchLanguage('fr')" est appelé directement
  if (typeof window.switchLanguage !== "function") {
    window.switchLanguage = function (lang) {
      lang = String(lang || "").toLowerCase();
      if (LANGS.indexOf(lang) === -1) return;
      var next = targetUrl(lang);
      if (next && next !== location.pathname) {
        location.href = next + location.search + location.hash;
      }
    };
  }
})();
