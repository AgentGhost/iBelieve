(() => {
  const root = document.documentElement;
  const en = root.lang === 'en';
  const view = document.body.dataset.view;
  const one = selector => document.querySelector(selector);
  const all = selector => [...document.querySelectorAll(selector)];

  // Revalidate bookmarked pages without downloading the entire reader on every visit.
  async function checkBuild() {
    if (!root.dataset.build || !/^https?:$/.test(location.protocol)) return;
    try {
      const response = await fetch('versions.json?check=' + Date.now(), { cache: 'no-store' });
      if (!response.ok) return;
      const versions = await response.json();
      const url = new URL(location.href);
      const latest = versions[url.pathname.split('/').pop()];
      if (!/^[a-f0-9]{12}$/.test(latest) || latest === root.dataset.build) return;
      // A rollout can briefly serve older HTML even for the new URL.
      if (url.searchParams.get('v') === latest) return;
      url.searchParams.set('v', latest);
      location.replace(url);
    } catch { /* Keep the current copy readable offline. */ }
  }
  window.addEventListener('pageshow', checkBuild);

  function read(key) {
    try { return localStorage.getItem('glaubensgrundlagen.' + key); }
    catch { return null; }
  }

  function save(key, value) {
    try { localStorage.setItem('glaubensgrundlagen.' + key, value); }
    catch { /* Browser storage is optional. */ }
  }

  // Appearance is shared across the reader, archive and specimens.
  const theme = one('.theme');
  const darkMode = matchMedia('(prefers-color-scheme: dark)');
  function setTheme(dark) {
    root.dataset.theme = dark ? 'dark' : 'light';
    theme.setAttribute('aria-pressed', String(dark));
    for (const tile of all('[data-token]')) {
      const color = getComputedStyle(root).getPropertyValue(tile.dataset.token).trim();
      tile.querySelector('output').textContent = color.toUpperCase();
    }
  }
  theme.hidden = false;
  setTheme((read('theme') || (darkMode.matches ? 'dark' : 'light')) === 'dark');
  theme.addEventListener('click', () => {
    setTheme(root.dataset.theme !== 'dark');
    save('theme', root.dataset.theme);
  });
  darkMode.addEventListener('change', event => {
    if (!read('theme')) setTheme(event.matches);
  });

  let scale = Number(read('size')) || 100;
  const steps = all('[data-step]');
  function typeMetrics() {
    for (const label of all('.type-spec code')) {
      const style = getComputedStyle(label.nextElementSibling);
      const metrics = label.querySelector('span') || label.appendChild(document.createElement('span'));
      metrics.textContent = Math.round(parseFloat(style.fontSize)) + ' px / ' + Math.round(parseFloat(style.lineHeight)) + ' px';
    }
  }
  function setSize(value) {
    scale = Math.min(150, Math.max(80, value));
    root.style.setProperty('--scale', scale / 100);
    typeMetrics();
    for (const button of steps) {
      const step = Number(button.dataset.step);
      if (!step) button.querySelector('output').textContent = scale + '%';
      button.disabled = (step < 0 && scale <= 80) || (step > 0 && scale >= 150);
    }
  }
  one('.resize').hidden = false;
  setSize(scale);
  window.addEventListener('resize', typeMetrics);
  steps.forEach(button => button.addEventListener('click', () => {
    const step = Number(button.dataset.step);
    setSize(step ? scale + step * 10 : 100);
    save('size', scale);
  }));

  const menus = all('.menu');
  const contents = one('.layout > .contents details');
  const compact = matchMedia('(max-width: 820px)');
  const dropdown = () => compact.matches || view === 'reader';
  function closeMenus(except) {
    menus.forEach(menu => {
      if (menu !== except) menu.open = false;
    });
    if (dropdown() && contents && contents !== except) contents.open = false;
  }
  document.addEventListener('click', event => closeMenus(event.target.closest('details')));
  document.addEventListener('focusin', event => closeMenus(event.target.closest('details')));
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    const open = menus.find(menu => menu.open) || (dropdown() && contents?.open && contents);
    if (open) open.querySelector('summary').focus();
    closeMenus();
  });

  // Keep the highlighted chapter in view in short, independently scrollable rails.
  const links = all('.layout > .contents ol a');
  function revealRow() {
    if (!contents?.open) return;
    const rail = contents.querySelector('ol:not([hidden])');
    const row = rail.querySelector('[aria-current]')?.closest('li');
    if (!row) return;
    const bounds = rail.getBoundingClientRect();
    const rect = row.getBoundingClientRect();
    if (rect.top < bounds.top || rect.height > bounds.height) rail.scrollTop += rect.top - bounds.top;
    else if (rect.bottom > bounds.bottom) rail.scrollTop += rect.bottom - bounds.bottom;
  }
  contents?.addEventListener('toggle', revealRow);
  const chapters = links.map(link => document.getElementById(link.hash.slice(1)));
  const tabs = all('.masthead [data-page]');
  const progress = one('.progress');
  let active;
  function updatePosition() {
    const distance = root.scrollHeight - innerHeight;
    const ratio = distance > 0 ? Math.min(1, Math.max(0, scrollY / distance)) : 0;
    progress.style.setProperty('--progress', ratio);
    if (!contents) return;
    const offset = parseFloat(getComputedStyle(chapters[0]).scrollMarginTop) + 32;
    let index = 0;
    for (let i = 1; i < chapters.length; i++) {
      if (chapters[i].getBoundingClientRect().top <= offset || ratio >= .999) index = i;
    }
    const current = links[index];
    if (view === 'reader' || view === 'design') {
      const target = scrollY > 50 ? current.hash : '';
      for (const link of all('.masthead .language a')) {
        if (link.hash !== target) link.hash = target;
      }
    }
    if (current === active) return;
    active?.removeAttribute('aria-current');
    active = current;
    active.setAttribute('aria-current', 'location');
    revealRow();
    if (view === 'reader') {
      const page = current.hash === '#verlauf' ? 'history' : 'reader';
      for (const tab of tabs) {
        if (tab.dataset.page === page) tab.setAttribute('aria-current', 'page');
        else tab.removeAttribute('aria-current');
      }
    }
  }
  let pendingChapter = linkedChapter();
  const order = one('#psalm-order');
  if (order) {
    const example = view === 'design';
    const menu = order.closest('.contents').querySelector('details');
    order.closest('.reader-tools').hidden = false;
    // Preserve the published numbering and anchors in either reading order.
    const original = [...menu.querySelectorAll('.toc-psalm')].map((badge, i) => {
      const link = badge.closest('a');
      return {
        chapter: example ? null : chapters[i], link, psalm: Number(badge.dataset.psalm),
        title: example ? link.innerText.trim() : chapters[i].querySelector('h2').textContent
      };
    });
    const byPsalm = [...original].sort((a, b) => a.psalm - b.psalm);
    const firstChange = original.findIndex((row, i) => row !== byPsalm[i]);
    const status = document.createElement('div');
    status.className = 'order-status';
    status.setAttribute('role', 'status');
    menu.after(status);
    let highlightTimer;
    function showOrder(rows) {
      if (firstChange < 0) return;
      const label = order.checked ? order.labels[0].textContent.trim() : (en ? 'Systematic' : 'Systematisch');
      status.textContent = label + (en ? '. Position ' : '. Platz ') +
        (firstChange + 1) + ': ' + rows[firstChange].title;
      clearTimeout(highlightTimer);
      menu.classList.remove('order-changed');
      // Restart the glow even when the reader switches back immediately.
      void menu.offsetWidth;
      menu.classList.add('order-changed');
      highlightTimer = setTimeout(() => menu.classList.remove('order-changed'), 2400);
    }
    function applyOrder(announce = false) {
      const psalms = order.checked;
      const rows = psalms ? byPsalm : original;
      if (example) {
        const list = menu.querySelector('ol');
        list.append(...rows.map(row => row.link.closest('li')));
        list.scrollTop = 0;
        if (announce) showOrder(rows);
        return;
      }
      const current = active && document.querySelector(active.hash);
      const before = current?.getBoundingClientRect().top;
      if (current && Math.abs(before - parseFloat(getComputedStyle(current).scrollMarginTop)) < 3) {
        pendingChapter = current;
      }
      const history = chapters.at(-1);
      const lastRow = links.at(-1).closest('li');
      rows.forEach(({chapter, link}, i) => {
        history.before(chapter);
        lastRow.before(link.closest('li'));
        chapters[i] = chapter;
        links[i] = link;
      });
      if (current && scrollY > 0) window.scrollBy(0, current.getBoundingClientRect().top - before);
      updatePosition();
      if (announce) showOrder(rows);
    }
    order.checked = !example && read('psalm-order') === '1';
    if (order.checked) applyOrder();
    order.addEventListener('change', () => {
      if (!example) save('psalm-order', order.checked ? '1' : '0');
      applyOrder(true);
    });
  }
  if (contents) {
    contents.open = !dropdown();
    compact.addEventListener('change', () => { contents.open = !dropdown(); });
    links.forEach(link => link.addEventListener('click', () => {
      if (dropdown()) contents.open = false;
    }));
  }
  // Online verse previews above a linked chapter can expand after the browser jumps to it.
  function linkedChapter() {
    return chapters.find(chapter => '#' + chapter.id === location.hash);
  }
  window.addEventListener('hashchange', () => { pendingChapter = linkedChapter(); });
  for (const event of ['pointerdown', 'wheel', 'touchmove', 'keydown']) {
    window.addEventListener(event, () => { pendingChapter = null; }, { passive: true });
  }
  window.addEventListener('scroll', updatePosition, { passive: true });
  new ResizeObserver(() => {
    if (pendingChapter) pendingChapter.scrollIntoView({ block: 'start', behavior: 'instant' });
    updatePosition();
  }).observe(document.body);
  updatePosition();

  const toast = one('.toast');
  let messageTimer;
  async function copy(value) {
    try {
      await navigator.clipboard.writeText(value);
      toast.textContent = en ? 'Copied' : 'Kopiert';
      toast.hidden = false;
      clearTimeout(messageTimer);
      messageTimer = setTimeout(() => { toast.hidden = true; }, 1800);
    } catch {
      window.prompt(en ? 'Copy manually' : 'Manuell kopieren', value);
    }
  }
  all('[data-token]').forEach(tile => {
    tile.addEventListener('click', () => copy(tile.querySelector('output').textContent));
  });
  for (const button of all('[data-link]')) {
    button.hidden = false;
    button.addEventListener('click', () => copy(new URL('#' + button.dataset.link, location.href).href));
  }
  const toggle = one('#inline-verses');
  all('.print').forEach(button => button.addEventListener('click', () => {
    if (button.getAttribute('aria-disabled') === 'true' && toggle) {
      const message = en
        ? 'Printing is disabled for copyright reasons while “Inline verses” is active.\n\nDisable inline verses to start printing?'
        : 'Drucken ist aus urheberrechtlichen Gründen deaktiviert, solange „Verse im Text“ aktiv ist.\n\nSollen die Verse im Text deaktiviert werden, um das Drucken zu starten?';
      if (!window.confirm(message)) return;
      toggle.checked = false;
      toggle.dispatchEvent(new Event('change'));
      void root.offsetHeight;
      requestAnimationFrame(() => setTimeout(() => window.print(), 0));
      return;
    }
    window.print();
  }));

  const filter = one('#changes-only');
  if (filter) {
    one('.filter').hidden = false;
    filter.addEventListener('change', () => {
      one('.diff-text').classList.toggle('changes-only', filter.checked);
      const empty = one('.empty');
      if (empty) empty.hidden = !filter.checked || Boolean(one('.diff-text ins, .diff-text del'));
    });
  }

  if (!toggle) return;
  const key = 'verse-popup';
  const preference = view === 'design' ? '1' : read(key);
  // Existing preferences store whether the popup is enabled.
  toggle.checked = preference === null ? !matchMedia('(hover: hover) and (pointer: fine)').matches : preference === '0';
  root.classList.toggle('hover-mode', !toggle.checked);
  toggle.closest('.reader-tools').hidden = false;

  function updatePrint() {
    const blocked = toggle.checked;
    const label = en
      ? (blocked ? 'Printing disabled while inline verses are active' : 'Print')
      : (blocked ? 'Drucken deaktiviert, solange „Verse im Text“ aktiv ist' : 'Drucken');
    for (const button of all('.print')) {
      if (blocked) button.setAttribute('aria-disabled', 'true');
      else button.removeAttribute('aria-disabled');
      button.title = label;
      button.setAttribute('aria-label', label);
    }
  }
  updatePrint();

  const popup = document.createElement('div');
  popup.className = 'verse-popup';
  popup.id = 'verse-preview';
  popup.setAttribute('role', 'tooltip');
  popup.hidden = true;
  document.body.appendChild(popup);
  let currentLink;
  let closeTimer;
  function hide() {
    clearTimeout(closeTimer);
    popup.hidden = true;
    popup.replaceChildren();
    currentLink?.removeAttribute('aria-describedby');
    currentLink = null;
  }
  function scheduleClose() {
    clearTimeout(closeTimer);
    closeTimer = setTimeout(hide, 230);
  }
  // Bible Gateway's preview service returns JSONP. Share requests within this page.
  const version = en ? 'NKJV' : 'SCH2000';
  const previews = new Map();
  let requestId = 0;
  function fetchVerse(reference) {
    if (previews.has(reference)) return previews.get(reference);
    const pending = new Promise(resolve => {
      const callback = 'iBelieveVerse' + (++requestId);
      const script = document.createElement('script');
      const params = new URLSearchParams({ search: reference, version, callback });
      script.src = 'https://www.biblegateway.com/share/tooltips/data/?' + params;
      script.referrerPolicy = 'no-referrer';
      const timeout = setTimeout(() => finish(null), 12000);
      function finish(text) {
        clearTimeout(timeout);
        script.remove();
        delete window[callback];
        if (!text) previews.delete(reference);
        resolve(text);
      }
      window[callback] = data => {
        const text = data?.version === version && typeof data.text === 'string' ? data.text.trim() : '';
        finish(text && !text.endsWith('...') ? text : null);
      };
      script.onerror = () => finish(null);
      document.head.appendChild(script);
    });
    previews.set(reference, pending);
    return pending;
  }

  function verseLine(number, text) {
    const line = document.createElement('p');
    const marker = document.createElement('span');
    marker.className = 'vn';
    marker.textContent = number;
    line.append(marker, ' ');
    // Keep supplied words in italics and divine-name small caps. Never insert provider markup into the reader.
    const parsed = new DOMParser().parseFromString(text, 'text/html');
    for (const node of parsed.body.childNodes) {
      if (node.nodeName === 'I' || node.nodeName === 'EM') {
        const emphasis = document.createElement('i');
        emphasis.textContent = node.textContent;
        line.append(emphasis);
      } else if (node.nodeName === 'SPAN' && /small-caps/i.test(node.getAttribute('style') || '')) {
        const caps = document.createElement('span');
        caps.className = 'small-caps';
        caps.textContent = node.textContent;
        line.append(caps);
      } else {
        line.append(node.textContent);
      }
    }
    return line;
  }

  async function loadPassage(container) {
    const { chapter, verses } = container.dataset;
    const numbers = verses.split(' ');
    const note = document.createElement('p');
    note.className = 'note';
    note.textContent = en ? 'Loading NKJV…' : 'Lädt SLT…';
    container.replaceChildren(note);
    const lines = await Promise.all(numbers.map(n => fetchVerse(chapter + ':' + n)));
    if (!container.isConnected) return;
    if (lines.some(text => !text)) {
      note.textContent = en ? 'Preview unavailable.' : 'Vorschau nicht verfügbar.';
      if (popup.contains(container) && currentLink) {
        const link = document.createElement('a');
        link.href = currentLink.href;
        link.textContent = en ? 'Read on Bible Gateway' : 'Auf Bible Gateway lesen';
        note.append(link);
      }
      return;
    }
    container.replaceChildren(...lines.map((text, i) => verseLine(numbers[i], text)));
  }

  const nearby = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      nearby.unobserve(entry.target);
      loadPassage(entry.target);
    }
  }, { rootMargin: '240px' });
  all('.block .preview, .psalm .preview, .fixed-example .preview').forEach(container => nearby.observe(container));

  // Keep the chapter order intact. Only the independent reader follows Psalm 120–134.
  const reader = one('.psalm-reader');
  if (reader) {
    const groups = reader.querySelectorAll('section');
    const scroll = reader.querySelector('.psalm-scroll');
    const cards = all('.chapter .psalm').sort((a, b) => a.dataset.psalm - b.dataset.psalm);
    cards.forEach((card, index) => {
      const excerpt = card.querySelector('.psalm-verse').cloneNode(true);
      const chapter = card.closest('.chapter');
      const returnLink = document.createElement('a');
      returnLink.className = 'psalm-chapter';
      returnLink.href = '#' + chapter.id;
      returnLink.textContent = chapter.querySelector('h2').textContent;
      returnLink.addEventListener('click', () => reader.close());
      excerpt.append(returnLink);
      groups[Math.floor(index / 3)].append(excerpt);
      nearby.observe(excerpt.querySelector('.preview'));
      const open = card.querySelector('.explore');
      open.hidden = false;
      open.addEventListener('click', () => {
        hide();
        reader.showModal();
        const start = index % 3 ? excerpt : excerpt.parentElement;
        scroll.scrollTop += start.getBoundingClientRect().top - scroll.getBoundingClientRect().top - 16;
      });
    });
    reader.addEventListener('click', event => {
      if (event.target === reader) reader.close();
    });
  }

  function show(link) {
    if (toggle.checked || !link) return;
    clearTimeout(closeTimer);
    if (currentLink === link) return;
    hide();
    const block = link.closest('.block');
    if (!block) return;
    const passage = [...block.querySelectorAll('.passage')].find(item => item.href === link.href);
    if (!passage) return;
    const copy = passage.closest('blockquote').cloneNode(true);
    copy.querySelector('.context').remove();
    copy.querySelector('.passage').replaceWith(passage.textContent);
    popup.appendChild(copy);
    popup.hidden = false;
    popup.scrollTop = 0;
    currentLink = link;
    const preview = copy.querySelector('.preview');
    if (preview) loadPassage(preview);
    link.setAttribute('aria-describedby', popup.id);
    positionPopup();
  }

  function positionPopup() {
    if (!currentLink) return;
    const rect = currentLink.getBoundingClientRect();
    const below = innerHeight - rect.bottom - 20;
    const above = rect.top - one('.masthead').offsetHeight - 20;
    popup.style.maxHeight = Math.max(60, below, above) + 'px';
    const left = Math.max(12, Math.min(rect.left, root.clientWidth - popup.offsetWidth - 12));
    const top = popup.offsetHeight <= below || below > above ? rect.bottom + 8 : rect.top - popup.offsetHeight - 8;
    popup.style.left = left + scrollX + 'px';
    popup.style.top = top + scrollY + 'px';
  }
  new ResizeObserver(positionPopup).observe(popup);
  toggle.addEventListener('change', () => {
    hide();
    const offset = parseFloat(getComputedStyle(chapters[0]).scrollMarginTop);
    const anchor = all('main .block, main .chapter-bar, #verlauf').find(element =>
      element.getBoundingClientRect().bottom > offset);
    const before = anchor?.getBoundingClientRect().top;
    root.classList.toggle('hover-mode', !toggle.checked);
    updatePrint();
    if (view === 'reader') {
      save(key, toggle.checked ? '0' : '1');
      if (anchor && scrollY > 0) {
        const target = Math.max(before, offset - anchor.offsetHeight + 48);
        window.scrollBy(0, anchor.getBoundingClientRect().top - target);
      }
    }
  });
  document.addEventListener('mouseover', event => show(event.target.closest('a.verse')));
  document.addEventListener('focusin', event => {
    const link = event.target.closest('a.verse');
    if (link) requestAnimationFrame(() => {
      if (document.activeElement === link) show(link);
    });
  });
  // The first tap previews the verse. A second tap follows its source link.
  let previewOnTap = false;
  document.addEventListener('pointerdown', event => {
    const link = event.target.closest('.block a.verse');
    previewOnTap = event.pointerType === 'touch' && !toggle.checked && link && currentLink !== link;
    if (!link && !popup.contains(event.target)) hide();
  });
  document.addEventListener('click', event => {
    const link = event.target.closest('.block a.verse');
    if (previewOnTap && link && event.detail) {
      event.preventDefault();
      show(link);
    }
    previewOnTap = false;
  });
  document.addEventListener('mouseout', event => {
    if (currentLink && event.target === currentLink) scheduleClose();
  });
  document.addEventListener('focusout', event => {
    if (currentLink && event.target === currentLink) scheduleClose();
  });
  popup.addEventListener('mouseenter', () => clearTimeout(closeTimer));
  popup.addEventListener('mouseleave', scheduleClose);
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape') hide();
  });
  window.addEventListener('resize', hide);
})();
