
function _mtmSafeGet(key) {
  try { return window._mtmSafeGet(key); } catch (e) { return null; }
}
function _mtmSafeSet(key, val) {
  try { window._mtmSafeSet(key, val); } catch (e) {}
}

let _mtmSwitchingLang = false;
let _mtmUserInitiatedLang = false;
document.addEventListener('click', (e) => {
  if (e.target && e.target.closest('[data-lang], [onclick*="switchLanguage"], [onclick*="changeLanguage"], #lang-menu-dropdown, .lang-option')) {
    _mtmUserInitiatedLang = true;
    setTimeout(() => { _mtmUserInitiatedLang = false; }, 1500);
  }
}, true);

function _mtmCanRedirect(targetUrl) {
  try {
    const u = new URL(targetUrl, window.location.href);
    if (u.pathname === window.location.pathname && u.search === window.location.search) return false;
    const key = 'mtm_i18n_bounce';
    const prev = window.sessionStorage.getItem(key);
    const pair = window.location.pathname + '->' + u.pathname;
    if (prev === pair) return false;
    window.sessionStorage.setItem(key, pair);
    return true;
  } catch (e) {
    return false;
  }
}

if (window.__mtmHubSkipI18nLang) { /* géré nativement sur les hubs blog */ }
/* =========================================================
   MOROCCO TRIP MAP — I18N ENGINE (COMPATIBILITÉ TOTAL DATA-LANG & ONCLICK)
   ========================================================= */

const SUPPORTED_LANGS = ['fr', 'en', 'es', 'ar'];
const DEFAULT_LANG = 'fr';

const allTranslations = {};
const pendingTasks = {};

let currentLang = null;
let currentTranslations = {};

/* =========================================================
   1. DRAPEAUX SVG NETS
   ========================================================= */

const I18N_FLAG_SVGS = {
    fr: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3 2" width="20" height="15" class="rounded-sm shadow-sm flex-shrink-0" aria-hidden="true"><rect width="3" height="2" fill="#ED2939"/><rect width="2" height="2" fill="#fff"/><rect width="1" height="2" fill="#002395"/></svg>`,
    en: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 30" width="20" height="15" class="rounded-sm shadow-sm flex-shrink-0" aria-hidden="true"><rect width="60" height="30" fill="#012169"/><path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" stroke-width="6"/><path d="M0,0 L60,30 M60,0 L0,30" stroke="#C8102E" stroke-width="2"/><path d="M30,0 v30 M0,15 h60" stroke="#fff" stroke-width="10"/><path d="M30,0 v30 M0,15 h60" stroke="#C8102E" stroke-width="6"/></svg>`,
    es: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 750 500" width="20" height="15" class="rounded-sm shadow-sm flex-shrink-0" aria-hidden="true"><rect width="750" height="500" fill="#c60b1e"/><rect y="125" width="750" height="250" fill="#ffc400"/></svg>`,
    ar: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 600" width="20" height="15" class="rounded-sm shadow-sm flex-shrink-0" aria-hidden="true"><rect width="900" height="600" fill="#c1272d"/><polygon fill="none" stroke="#006233" stroke-width="15" points="450,170 361,441 593,273 307,273 639,441"/></svg>`
};

/* =========================================================
   2. CHEMIN ABSOLU DES FICHIERS TRANSLATION
   ========================================================= */

const I18N_BASE_URL = (() => {
    const scripts = document.getElementsByTagName('script');
    for (let i = 0; i < scripts.length; i++) {
        const src = scripts[i].src;
        if (src && src.includes('i18n.js')) {
            return src.replace(/i18n\.js(\?.*)?$/, '');
        }
    }
    return '/js/';
})();

function getNestedTranslation(object, path) {
    if (!object || !path) return null;
    return path.split('.').reduce((accumulator, key) => accumulator?.[key], object) ?? null;
}

async function fetchJson(url) {
    try {
        const response = await fetch(url, { cache: 'no-store' });
        if (!response.ok) return null;
        return await response.json();
    } catch (e) {
        return null;
    }
}

function collectI18nSections() {
    const sections = new Set();
    function addKey(key) {
        if (!key) return;
        const section = key.trim().split('.')[0];
        if (section) sections.add(section);
    }

    document.querySelectorAll('[data-i18n]').forEach(el => addKey(el.getAttribute('data-i18n')));
    document.querySelectorAll('[data-i18n-placeholder]').forEach(el => addKey(el.getAttribute('data-i18n-placeholder')));
    document.querySelectorAll('[data-i18n-attr]').forEach(el => {
        const rules = el.getAttribute('data-i18n-attr') || '';
        rules.split(',').forEach(rule => {
            const key = rule.split(':').slice(1).join(':').trim();
            addKey(key);
        });
    });

    return sections;
}

function updateLanguageDOM(langData) {
    currentTranslations = langData || {};

    /* 0. HTML RICHE */
    document.querySelectorAll('[data-i18n-html]').forEach((element) => {
        const key = element.getAttribute('data-i18n-html');
        const value = getNestedTranslation(langData, key);
        if (value !== null && value !== undefined) {
            element.innerHTML = value;
        }
    });

    /* 1. TEXTES */
    document.querySelectorAll('[data-i18n]').forEach(element => {
        const key = element.getAttribute('data-i18n');
        const value = getNestedTranslation(langData, key);
        if (value !== null && value !== undefined) {
            element.textContent = value;
        }
    });

    /* 2. PLACEHOLDERS */
    document.querySelectorAll('[data-i18n-placeholder]').forEach(element => {
        const key = element.getAttribute('data-i18n-placeholder');
        const value = getNestedTranslation(langData, key);
        if (value !== null && value !== undefined) {
            element.placeholder = value;
        }
    });

    /* 3. ATTRIBUTS */
    document.querySelectorAll('[data-i18n-attr]').forEach(element => {
        const rules = element.getAttribute('data-i18n-attr') || '';
        rules.split(',').forEach(rule => {
            const parts = rule.split(':');
            const attrName = parts[0]?.trim();
            const key = parts.slice(1).join(':').trim();
            if (!attrName || !key) return;
            const value = getNestedTranslation(langData, key);
            if (value !== null && value !== undefined) {
                element.setAttribute(attrName, value);
            }
        });
    });
}

/* =========================================================
   3. SYNCHRONISATION DU BOUTON ET DU DRAPEAU
   ========================================================= */

function syncLanguageSwitcherUI(lang) {
    const activeLang = lang || currentLang || DEFAULT_LANG;
    const langBtn = document.getElementById('lang-menu-button');

    if (langBtn) {
        const flagSvg = I18N_FLAG_SVGS[activeLang] || I18N_FLAG_SVGS[DEFAULT_LANG];
        
        // Reconstruction propre du contenu du bouton
        langBtn.innerHTML = `
            ${flagSvg}
            <span id="current-lang-label">${activeLang.toUpperCase()}</span>
            <svg class="w-4 h-4 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>
        `;
    }
}

async function ensureLangData(lang, sections) {
    const base = `${I18N_BASE_URL}translations/${lang}/`;
    const dict = allTranslations[lang] || (allTranslations[lang] = {});
    const tasks = pendingTasks[lang] || (pendingTasks[lang] = {});

    const loadFile = (name, fileName) => {
        const cacheKey = `${lang}:${name}`;
        if (!tasks[cacheKey]) {
            tasks[cacheKey] = fetchJson(`${base}${fileName}`);
        }
        return tasks[cacheKey];
    };

    let coreData = await loadFile('core', 'core.json');
    if (coreData && typeof coreData === 'object') {
        Object.assign(dict, coreData);
    }

    const missingSections = Array.from(sections || []).filter(name => !(name in dict));
    if (missingSections.length) {
        const loadedData = await Promise.all(
            missingSections.map(name => loadFile(name, `${encodeURIComponent(name)}.json`))
        );
        missingSections.forEach((name, index) => {
            if (loadedData[index] && typeof loadedData[index] === 'object') {
                dict[name] = loadedData[index];
            }
        });
    }

    return dict;
}

/* =========================================================
   4. CHANGEMENT DE LANGUE
   ========================================================= */

window.switchLanguage = window.changeLanguage = async function(lang) {
  try { localStorage.setItem('preferred_lang', String(lang).toLowerCase()); } catch(e) {}
    if (!SUPPORTED_LANGS.includes(lang)) return;

    currentLang = lang;
    _mtmSafeSet('preferred_lang', lang);
    syncLanguageSwitcherUI(lang);

    const dropdown = document.getElementById('lang-menu-dropdown');
    if (dropdown) {
        dropdown.classList.add('hidden');
    }

    document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
    document.documentElement.lang = lang;

    const targetUrl = buildTargetLangUrl(lang);
    const currentFull = window.location.pathname + window.location.search + window.location.hash;
    if (targetUrl && targetUrl !== currentFull) {
        if (_mtmUserInitiatedLang && !_mtmSwitchingLang && _mtmCanRedirect(targetUrl)) { _mtmSwitchingLang = true; window.location.href = targetUrl; }
        return;
    }

    try {
        const sections = collectI18nSections();
        const dict = await ensureLangData(lang, sections);
        updateLanguageDOM(dict);
        window.dispatchEvent(
            new CustomEvent('languageChanged', {
                detail: { lang, translations: dict }
            })
        );
    } catch (error) {
        console.error(`[i18n] Erreur lors du chargement de "${lang}":`, error);
    }
};

window.i18n = {
    changeLanguage: window.switchLanguage,
    switchLanguage: window.switchLanguage,
    ensureSections: async function(names) {
        if (!currentLang) return currentTranslations;
        const dict = await ensureLangData(currentLang, names);
        currentTranslations = dict;
        return dict;
    },
    getTranslation: function(path) {
        return getNestedTranslation(currentTranslations, path);
    },
    getPhotoLabel: function(n) {
        const template = getNestedTranslation(currentTranslations, 'common.photo') || getNestedTranslation(currentTranslations, 'places.common.photo');
        return typeof template === 'string' ? template.replace('{n}', String(n)) : `Photo ${n}`;
    }
};

/* =========================================================
   5. ÉCOUTEURS D'ÉVÉNEMENTS (ONCLICK & DATA-LANG)
   ========================================================= */

function buildTargetLangUrl(targetLang) {
  // mtmKeepArticle
  const loc = window.location;
  const pathname = loc.pathname || '/';
  const parts = pathname.split('/').filter(Boolean);
  const langs = (typeof SUPPORTED_LANGS !== 'undefined' && Array.isArray(SUPPORTED_LANGS))
    ? SUPPORTED_LANGS.map(s => String(s).toLowerCase())
    : ['fr', 'en', 'es', 'ar'];
  const tLang = String(targetLang || '').toLowerCase();
  if (!langs.includes(tLang)) return null;
  const langIdx = parts.findIndex(seg => langs.includes(seg.toLowerCase()));
  if (langIdx !== -1) {
    const nextParts = parts.slice();
    nextParts[langIdx] = tLang;
    return '/' + nextParts.join('/') + (loc.search || '') + (loc.hash || '');
  }

    if (!SUPPORTED_LANGS.includes(targetLang)) return null;
    const pathname = window.location.pathname || '/';
    const parts = pathname.split('/').filter(Boolean);
    const langIdx = parts.findIndex((seg) => SUPPORTED_LANGS.includes(seg.toLowerCase()));

    let newParts;
    if (langIdx !== -1) {
        newParts = parts.slice();
        newParts[langIdx] = targetLang;
    } else if (parts.length > 0 && parts[0].toLowerCase() === 'moroccotripmap') {
        const rest = parts.slice(1);
        if (rest.length > 0 && rest[rest.length - 1].endsWith('.html')) {
            newParts = ['Moroccotripmap', targetLang, ...rest];
        } else {
            newParts = ['Moroccotripmap', targetLang, ...rest];
        }
    } else {
        newParts = [targetLang, ...parts];
    }

    let nextPath = '/' + newParts.join('/');
    if (pathname.endsWith('/') && !nextPath.endsWith('/')) {
        nextPath += '/';
    }
    return nextPath + window.location.search + window.location.hash;
}

function detectUrlLang() {
    const parts = window.location.pathname.split('/').filter(Boolean);
    for (const seg of parts) {
        const low = seg.toLowerCase();
        if (SUPPORTED_LANGS.includes(low)) return low;
    }
    return null;
}

function initI18n() {
    const urlLang = detectUrlLang();
    const savedLang = _mtmSafeGet('preferred_lang');
    const initialLang = urlLang || (SUPPORTED_LANGS.includes(savedLang) ? savedLang : DEFAULT_LANG);

    // Charger la langue active
    window.switchLanguage(initialLang);

    // Toggle explicite du bouton menu langue
    const langBtn = document.getElementById('lang-menu-button');
    if (langBtn && !langBtn.dataset.i18nBound) {
        langBtn.dataset.i18nBound = '1';
        langBtn.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopPropagation();
            const dropdown = document.getElementById('lang-menu-dropdown');
            if (dropdown) {
                const isHidden = dropdown.classList.contains('hidden');
                dropdown.classList.toggle('hidden', !isHidden);
                langBtn.setAttribute('aria-expanded', isHidden ? 'true' : 'false');
            }
        });
    }

    // Bascule propre (ouvrir / fermer) pour le bouton menu hamburger
    const hamCandidates = document.querySelectorAll('#mobile-menu-button, #hamburger-btn, [data-mobile-menu-toggle], [aria-label*="menu" i], [aria-label*="Menu" i]');
    hamCandidates.forEach((btn) => {
        if (btn.id === 'lang-menu-button' || btn.closest('#lang-menu-container') || btn.dataset.hamBound) return;
        btn.dataset.hamBound = '1';
        btn.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopPropagation();
            const mobileMenu = document.getElementById('mobile-menu') || document.getElementById('mobile-nav') || document.querySelector('[data-mobile-menu]');
            if (mobileMenu) {
                const willOpen = mobileMenu.classList.contains('hidden');
                mobileMenu.classList.toggle('hidden', !willOpen);
                btn.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
            }
        });
    });

    // Fermer le menu mobile avec la touche Escape ou au clic sur un lien interne du menu
    if (!document.body.dataset.hamEscBound) {
        document.body.dataset.hamEscBound = '1';
        document.addEventListener('keydown', function (e) {
            if (e.key === 'Escape') {
                const mobileMenu = document.getElementById('mobile-menu') || document.getElementById('mobile-nav') || document.querySelector('[data-mobile-menu]');
                if (mobileMenu && !mobileMenu.classList.contains('hidden')) {
                    mobileMenu.classList.add('hidden');
                }
            }
        });
    }

    // Écoute globale pour intercepter :
    // 1. Les clics sur les boutons [data-lang="..."] (comme sur destinations.html)
    // 2. La fermeture automatique du menu dropdown si on clique ailleurs
    document.addEventListener('click', (e) => {
        const langOptionBtn = e.target.closest('[data-lang]');
        
        // S'il s'agit d'une option du menu avec data-lang="fr|en|es|ar"
        if (langOptionBtn) {
            e.preventDefault();
            const targetLang = langOptionBtn.getAttribute('data-lang');
            if (targetLang) {
                window.switchLanguage(targetLang);
            }
            return;
        }

        // Fermer le menu si le clic a lieu à l'extérieur
        const langContainer = e.target.closest('#lang-menu-button, #lang-menu-dropdown');
        if (!langContainer) {
            const dropdown = document.getElementById('lang-menu-dropdown');
            if (dropdown) {
                dropdown.classList.add('hidden');
            }
        }
    });
}

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initI18n);
} else {
    initI18n();
}


// [GLOBAL-LANG-CAPTURE-FIX]
(function () {
    function getDropdown() {
        return document.getElementById('lang-menu-dropdown');
    }
    function getLangBtn() {
        return document.getElementById('lang-menu-button');
    }
    document.addEventListener('click', function (e) {
        const target = e.target;
        if (!target || !target.closest) return;

        const langOption = target.closest('[data-lang]');
        if (langOption) {
            const chosen = (langOption.getAttribute('data-lang') || '').toLowerCase().trim();
            if (typeof SUPPORTED_LANGS !== 'undefined' && SUPPORTED_LANGS.includes(chosen)) {
                e.preventDefault();
                e.stopPropagation();
                if (typeof window.switchLanguage === 'function') {
                    window.switchLanguage(chosen);
                }
                return;
            }
        }

        const btn = target.closest('#lang-menu-button');
        if (btn) {
            e.preventDefault();
            e.stopPropagation();
            const dd = getDropdown();
            if (dd) {
                const willOpen = dd.classList.contains('hidden');
                dd.classList.toggle('hidden', !willOpen);
                btn.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
            }
            return;
        }

        const insideMenu = target.closest('#lang-menu-container, #lang-menu-button, #lang-menu-dropdown');
        if (!insideMenu) {
            const dd = getDropdown();
            const b = getLangBtn();
            if (dd && !dd.classList.contains('hidden')) {
                dd.classList.add('hidden');
            }
            if (b) {
                b.setAttribute('aria-expanded', 'false');
            }
        }
    }, true);
})();


// [MOBILE-CATEGORIES-FIX]
(function () {
  document.addEventListener('click', function (e) {
    const btn = e.target && e.target.closest ? e.target.closest('#mobile-categories-btn') : null;
    if (!btn) return;
    e.preventDefault();
    e.stopPropagation();
    const candidates = [
      btn.getAttribute('aria-controls'),
      'mobile-categories-menu',
      'mobile-categories-dropdown',
      'categories-menu-dropdown'
    ].filter(Boolean);
    let panel = null;
    for (const id of candidates) {
      panel = document.getElementById(id);
      if (panel) break;
    }
    if (!panel && btn.nextElementSibling) {
      panel = btn.nextElementSibling;
    }
    if (panel) {
      const willOpen = panel.classList.contains('hidden');
      panel.classList.toggle('hidden', !willOpen);
      btn.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
      const arrow = btn.querySelector('[id*="arrow"], svg.transition-transform, .rotate-icon');
      if (arrow) arrow.classList.toggle('rotate-180', willOpen);
    }
  }, true);
})();

// --- UNIVERSAL_CAT_ACCORDION_GUARD ---
document.addEventListener('click', function (e) {
  const btn = e.target.closest('[data-categories-toggle], #categories-btn, #categories-menu-btn, #mobile-categories-btn, button[aria-controls*="categories"]');
  if (!btn) return;
  const panel =
    (btn.getAttribute('aria-controls') && document.getElementById(btn.getAttribute('aria-controls'))) ||
    btn.closest('[data-categories-container], .categories-group, li, div')?.querySelector('[data-categories-panel], #categories-menu, #categories-dropdown, #categories-menu-dropdown, ul, div.hidden, div:not([class*="flex-row"])');
  if (!panel || panel === btn) return;
  e.preventDefault();
  e.stopPropagation();
  const willOpen = panel.classList.contains('hidden');
  panel.classList.toggle('hidden', !willOpen);
  btn.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
}, true);
