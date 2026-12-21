(async function () {
  const container = document.getElementById("blog-list");
  if (!container) return;

  const res = await fetch("/Moroccotripmap/js/blog-manifest.json", { cache: "no-store" });
  if (!res.ok) return;
  const items = await res.json();

  function getLang() {
    const p = new URLSearchParams(location.search).get("lang");
    const l = (p || document.documentElement.lang || "fr").toLowerCase().slice(0, 2);
    return ["ar", "fr", "es"].includes(l) ? l : "fr";
  }

  function render() {
    const lang = getLang();
    const filtered = items.filter((x) => x.lang === lang);
    container.innerHTML = filtered
      .map((x) => `<a class="px-3 py-1.5 rounded-lg bg-white border border-sable/30 hover:border-vert text-sombre" href="/Moroccotripmap/${x.file}">${x.title || x.file}</a>`)
      .join("");
  }

  window.addEventListener("languageChanged", render);
  document.querySelectorAll("[data-blog-lang]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const lang = btn.getAttribute("data-blog-lang");
      if (["ar", "fr", "es"].includes(lang)) {
        document.documentElement.lang = lang;
        render();
      }
    });
  });

  render();
})();
