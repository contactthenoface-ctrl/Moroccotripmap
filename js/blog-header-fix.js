(function () {
  if (window.__mtmBlogHeaderFix) return;
  window.__mtmBlogHeaderFix = true;
  var LANGS = ["ar", "fr", "en", "es"];

  function targetUrl(lang) {
    var p = location.pathname;
    if (/\/(ar|fr|en|es)\//.test(p)) return p.replace(/\/(ar|fr|en|es)\//, "/" + lang + "/");
    var m = p.match(/^(.*)\/blog\/([^/]+)$/);
    if (m) return m[1] + (lang === "en" ? "/blog/" : "/" + lang + "/blog/") + m[2];
    return null;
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

    var opt = e.target.closest("#lang-menu-dropdown [data-lang], #lang-menu-dropdown [onclick*='switchLanguage'], #lang-menu-dropdown button, #lang-menu-dropdown a");
    if (opt) {
      var lang = (opt.getAttribute("data-lang") || "").toLowerCase();
      if (!lang) {
        var mm = (opt.getAttribute("onclick") || "").match(/switchLanguage\(['"]([a-z]{2})['"]\)/i);
        if (mm) lang = mm[1].toLowerCase();
      }
      if (!lang) {
        var t = (opt.textContent || "").trim().toLowerCase().slice(0, 2);
        if (LANGS.indexOf(t) !== -1) lang = t;
      }
      var next = LANGS.indexOf(lang) !== -1 ? targetUrl(lang) : null;
      if (next && next !== location.pathname) {
        e.preventDefault();
        location.href = next + location.search + location.hash;
      }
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
})();
