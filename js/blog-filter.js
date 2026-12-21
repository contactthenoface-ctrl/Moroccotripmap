(async function () {
  const container = document.getElementById("blog-list");
  if (!container) return;

  const res = await fetch("/Moroccotripmap/js/blog-manifest.json", { cache: "no-store" });
  const items = await res.json();

  const params = new URLSearchParams(location.search);
  let currentLang = params.get("lang") || document.documentElement.lang || "fr";
  if (!["ar", "fr", "es"].includes(currentLang)) currentLang = "fr";

  function render(lang) {
    const filtered = items.filter((x) => x.lang === lang);
    container.innerHTML = filtered
      .map((x) => `<a href="/Moroccotripmap/${x.file}">${x.title || x.file}</a>`)
      .join("");
  }

  document.querySelectorAll("[data-blog-lang]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const lang = btn.getAttribute("data-blog-lang");
      if (["ar", "fr", "es"].includes(lang)) render(lang);
    });
  });

  render(currentLang);
})();
