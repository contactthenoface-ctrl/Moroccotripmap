(function () {
  if (window.__mtmBlogNavReady) return;
  window.__mtmBlogNavReady = true;

  function getBase() {
    const dataEl = document.getElementById("mtm-blog-data");
    if (dataEl) {
      try {
        const parsed = JSON.parse(dataEl.textContent || "{}");
        if (parsed.base) return parsed.base.replace(/\/+$/, "");
      } catch (_) {}
    }
    return location.pathname.includes("/Moroccotripmap") ? "/Moroccotripmap" : "";
  }

  window.toggleMobileCategories = function () {
    const dd = document.getElementById("mobile-categories-dropdown");
    const btn = document.getElementById("mobile-categories-btn");
    const arrow = document.getElementById("categories-arrow");
    if (!dd) return;
    const isHidden = dd.classList.toggle("hidden");
    if (btn) btn.setAttribute("aria-expanded", String(!isHidden));
    if (arrow) arrow.classList.toggle("rotate-180", !isHidden);
  };

  document.addEventListener("click", function (e) {
    const langBtn = e.target.closest("#lang-menu-button");
    const langDrop = document.getElementById("lang-menu-dropdown");
    const mobBtn = e.target.closest("#mobile-menu-button");
    const mobMenu = document.getElementById("mobile-menu");
    const langChoice = e.target.closest("[data-lang]");

    if (langChoice) {
      e.preventDefault();
      const code = langChoice.getAttribute("data-lang");
      if (code) {
        window.location.href = getBase() + "/" + code + "/blog/";
      }
      return;
    }

    if (langBtn && langDrop) {
      e.preventDefault();
      e.stopPropagation();
      langDrop.classList.toggle("hidden");
      if (mobMenu) mobMenu.classList.add("hidden");
      return;
    }

    if (mobBtn && mobMenu) {
      e.preventDefault();
      e.stopPropagation();
      const isHidden = mobMenu.classList.toggle("hidden");
      mobBtn.setAttribute("aria-expanded", String(!isHidden));
      if (langDrop) langDrop.classList.add("hidden");
      return;
    }

    if (langDrop && !langDrop.contains(e.target)) {
      langDrop.classList.add("hidden");
    }
  });
})();
