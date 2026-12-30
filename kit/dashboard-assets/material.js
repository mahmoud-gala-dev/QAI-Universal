(() => {
  const searchInput = document.querySelector('#search');
  const statusSelect = document.querySelector('#status');
  const moduleSelect = document.querySelector('#module');
  const severitySelect = document.querySelector('#severity');
  const navSearch = document.querySelector('#navSearch');
  const visibleBadge = document.querySelector('#visibleCount');
  const records = [...document.querySelectorAll('[data-record]')];
  const quickChips = [...document.querySelectorAll('.chip-btn[data-quick-status]')];

  const params = new URLSearchParams(location.search);
  let lang = params.get('lang') || 'en';
  let theme = params.get('theme') || 'auto';
  try {
    if (!params.has('lang')) lang = localStorage.getItem('qai-lang') || lang;
    if (!params.has('theme')) theme = localStorage.getItem('qai-theme') || theme;
  } catch {}

  let toastTimer = null;
  function showToast(message) {
    let el = document.querySelector('#qaiToast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'qaiToast';
      el.className = 'toast';
      el.setAttribute('role', 'status');
      el.setAttribute('aria-live', 'polite');
      document.body.append(el);
    }
    el.textContent = message;
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove('show'), 2200);
  }

  function applyPrefs() {
    lang = lang === 'ar' ? 'ar' : 'en';
    theme = ['dark', 'light', 'auto'].includes(theme) ? theme : 'auto';
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
    document.documentElement.dataset.theme = theme;

    document.querySelectorAll('[data-en][data-ar]').forEach((el) => {
      el.textContent = el.dataset[lang];
    });
    document.querySelectorAll('[data-en-placeholder][data-ar-placeholder]').forEach((el) => {
      el.placeholder = el.dataset[lang === 'ar' ? 'arPlaceholder' : 'enPlaceholder'];
    });
    const themeBtn = document.querySelector('#themeToggle');
    if (themeBtn) {
      const label = {
        auto: lang === 'ar' ? 'المظهر: تلقائي' : 'Theme: Auto',
        light: lang === 'ar' ? 'المظهر: فاتح' : 'Theme: Light',
        dark: lang === 'ar' ? 'المظهر: داكن' : 'Theme: Dark',
      }[theme];
      themeBtn.textContent = label;
    }
    try {
      localStorage.setItem('qai-lang', lang);
      localStorage.setItem('qai-theme', theme);
    } catch {}
    updateCount();
  }

  let currentVisible = records.length;
  function updateCount() {
    if (!visibleBadge) return;
    visibleBadge.textContent = records.length
      ? `${currentVisible} / ${records.length}`
      : '0';
  }

  function syncQuickChips() {
    const active = statusSelect ? statusSelect.value : '';
    quickChips.forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.quickStatus === active);
    });
  }

  function filterRecords() {
    const q = (searchInput?.value || '').trim().toLowerCase();
    const s = statusSelect?.value || '';
    const m = moduleSelect?.value || '';
    const v = severitySelect?.value || '';
    let count = 0;

    records.forEach((el) => {
      const matchText = !q || el.textContent.toLowerCase().includes(q);
      const matchStatus = !s || el.dataset.status === s;
      const matchModule = !m || el.dataset.module === m;
      const matchSeverity = !v || el.dataset.severity === v;
      const visible = matchText && matchStatus && matchModule && matchSeverity;
      el.hidden = !visible;
      if (visible) count += 1;
    });

    currentVisible = count;
    updateCount();
    syncQuickChips();
  }

  searchInput?.addEventListener('input', filterRecords);
  [statusSelect, moduleSelect, severitySelect].forEach((sel) => sel?.addEventListener('change', filterRecords));

  quickChips.forEach((btn) => {
    btn.addEventListener('click', () => {
      if (statusSelect) {
        statusSelect.value = btn.dataset.quickStatus || '';
        filterRecords();
      }
    });
  });

  document.querySelector('#clearFilters')?.addEventListener('click', () => {
    if (searchInput) searchInput.value = '';
    if (statusSelect) statusSelect.value = '';
    if (moduleSelect) moduleSelect.value = '';
    if (severitySelect) severitySelect.value = '';
    filterRecords();
  });

  navSearch?.addEventListener('input', () => {
    const q = navSearch.value.trim().toLowerCase();
    document.querySelectorAll('nav a').forEach((link) => {
      link.hidden = Boolean(q && !link.textContent.toLowerCase().includes(q));
    });
    document.querySelectorAll('nav .navgroup').forEach((grp) => {
      let next = grp.nextElementSibling;
      let anyVisible = false;
      while (next && next.tagName === 'A') {
        if (!next.hidden) anyVisible = true;
        next = next.nextElementSibling;
      }
      grp.hidden = !anyVisible;
    });
  });

  document.querySelector('#langToggle')?.addEventListener('click', () => {
    lang = lang === 'ar' ? 'en' : 'ar';
    applyPrefs();
  });

  document.querySelector('#themeToggle')?.addEventListener('click', () => {
    theme = theme === 'dark' ? 'light' : theme === 'light' ? 'auto' : 'dark';
    applyPrefs();
  });

  const nav = document.querySelector('nav');
  const backdrop = document.querySelector('#navBackdrop');
  const menuBtn = document.querySelector('#menuToggle');
  function setNavOpen(open) {
    nav?.classList.toggle('show', open);
    backdrop?.classList.toggle('show', open);
    menuBtn?.setAttribute('aria-expanded', String(open));
  }
  menuBtn?.addEventListener('click', () => setNavOpen(!nav?.classList.contains('show')));
  backdrop?.addEventListener('click', () => setNavOpen(false));

  document.querySelector('#expandAll')?.addEventListener('click', () => {
    records.filter((el) => !el.hidden).forEach((el) => { el.open = true; });
  });
  document.querySelector('#collapseAll')?.addEventListener('click', () => {
    records.forEach((el) => { el.open = false; });
  });

  // Image Lightbox (offline)
  let lightboxEl = null;
  function closeLightbox() {
    if (lightboxEl) {
      lightboxEl.remove();
      lightboxEl = null;
    }
  }
  function openLightbox(src, alt) {
    closeLightbox();
    lightboxEl = document.createElement('div');
    lightboxEl.className = 'lightbox';
    lightboxEl.setAttribute('role', 'dialog');
    lightboxEl.setAttribute('aria-modal', 'true');
    const img = document.createElement('img');
    img.src = src;
    img.alt = alt || '';
    const bar = document.createElement('div');
    bar.className = 'lightbox-bar';
    const caption = document.createElement('span');
    caption.textContent = alt || '';
    const closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.className = 'btn-ghost';
    closeBtn.textContent = lang === 'ar' ? 'إغلاق (Esc)' : 'Close (Esc)';
    closeBtn.addEventListener('click', closeLightbox);
    bar.append(caption, closeBtn);
    lightboxEl.append(img, bar);
    lightboxEl.addEventListener('click', (ev) => {
      if (ev.target === lightboxEl) closeLightbox();
    });
    document.body.append(lightboxEl);
    closeBtn.focus();
  }

  document.addEventListener('click', async (ev) => {
    const img = ev.target.closest('.gallery img, .evidence-img');
    if (img && img.src) {
      ev.preventDefault();
      openLightbox(img.src, img.alt);
      return;
    }

    const copyBtn = ev.target.closest('[data-copy]');
    if (copyBtn) {
      const target = document.getElementById(copyBtn.dataset.copy);
      if (!target) return;
      const text = target.value ?? target.textContent ?? '';
      let ok = false;
      try {
        await navigator.clipboard.writeText(text);
        ok = true;
      } catch {
        const area = document.createElement('textarea');
        area.value = text;
        document.body.append(area);
        area.select();
        ok = document.execCommand('copy');
        area.remove();
      }
      showToast(
        ok
          ? (lang === 'ar' ? 'تم النسخ إلى الحافظة' : 'Copied to clipboard')
          : (lang === 'ar' ? 'تعذر النسخ' : 'Copy failed')
      );
      return;
    }

    const link = ev.target.closest('nav a, a.card');
    if (link && link.getAttribute('href') && !link.getAttribute('href').startsWith('#')) {
      try {
        const u = new URL(link.href);
        if (u.protocol === 'file:' || u.origin === location.origin) {
          u.searchParams.set('lang', lang);
          u.searchParams.set('theme', theme);
          link.href = u.href;
        }
      } catch {}
    }
  });

  document.addEventListener('keydown', (ev) => {
    if (ev.key === 'Escape') {
      closeLightbox();
      setNavOpen(false);
    } else if (ev.key === '/' && searchInput && !['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName || '')) {
      ev.preventDefault();
      searchInput.focus();
    }
  });

  function revealHash() {
    try {
      const id = decodeURIComponent(location.hash.slice(1));
      const target = id ? document.getElementById(id) : null;
      if (target && target.matches('details')) {
        target.hidden = false;
        target.open = true;
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    } catch {}
  }

  window.addEventListener('hashchange', revealHash);
  applyPrefs();
  filterRecords();
  revealHash();
})();
