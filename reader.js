(function () {
  var KEY = 'glaubensgrundlagen.verse-popup';
  var cb = document.getElementById('hover-verses');
  if (!cb) return;

  var enabled = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  try {
    var stored = localStorage.getItem(KEY);
    if (stored === '0') enabled = false;
    else if (stored === '1') enabled = true;
  } catch (e) { /* Speicher nicht verfügbar – Einstellung bleibt transient */ }
  function applyMode() {
    cb.checked = enabled;
    document.documentElement.classList.toggle('hover-mode', enabled);
  }
  cb.closest('.controls').hidden = false;
  applyMode();

  /* Popup-Element anlegen */
  var popup = document.createElement('div');
  popup.className = 'verse-popup';
  popup.hidden = true;
  popup.id = 'verse-preview';
  popup.setAttribute('role', 'tooltip');
  document.body.appendChild(popup);

  var currentLink = null;

  var closeTimer;
  function cancelClose() { clearTimeout(closeTimer); }
  function scheduleClose() { cancelClose(); closeTimer = setTimeout(hide, 220); }

  function hide() {
    cancelClose();
    popup.hidden = true;
    if (currentLink) currentLink.removeAttribute('aria-describedby');
    currentLink = null;
  }

  function blockquoteFor(link) {
    var href = link.getAttribute('href');
    var scope = link.closest('.block') || document;
    var quotes = scope.querySelectorAll('.verse-col blockquote.scripture');
    for (var i = 0; i < quotes.length; i++) {
      var a = quotes[i].querySelector('a.passage');
      if (a && a.getAttribute('href') === href) return quotes[i];
    }
    return null;
  }

  function show(link) {
    cancelClose();
    if (!enabled || currentLink === link) return;
    var src = blockquoteFor(link);
    if (!src) { hide(); return; }
    hide();
    popup.textContent = '';
    var copy = src.cloneNode(true);
    copy.querySelectorAll('a').forEach(function (a) { a.replaceWith(a.textContent); });
    copy.querySelectorAll('iframe').forEach(function (frame) { frame.loading = 'eager'; frame.tabIndex = -1; });
    popup.appendChild(copy);
    popup.hidden = false;

    /* Position: unter der Zitation, im Viewport begrenzt */
    var r = link.getBoundingClientRect();
    var vw = document.documentElement.clientWidth;
    var vh = document.documentElement.clientHeight;
    var below = vh - r.bottom - 12;
    var above = r.top - 12;
    popup.style.maxHeight = Math.max(48, below, above) + 'px';
    var pw = popup.offsetWidth;
    var ph = popup.offsetHeight;
    var left = r.left;
    if (left + pw > vw - 8) left = Math.max(8, vw - pw - 8);
    var top = r.bottom + 8;
    if (top + ph > vh - 8) top = Math.max(8, r.top - ph - 8); /* oben einblenden */
    popup.style.left = (left + window.scrollX) + 'px';
    popup.style.top = (top + window.scrollY) + 'px';
    currentLink = link;
    link.setAttribute('aria-describedby', popup.id);
  }

  cb.addEventListener('change', function () {
    enabled = cb.checked;
    applyMode();
    hide();
    try { localStorage.setItem(KEY, enabled ? '1' : '0'); } catch (e) {}
  });

  document.addEventListener('mouseover', function (e) {
    if (!enabled) return;
    var link = e.target && e.target.closest ? e.target.closest('a.verse') : null;
    if (link) show(link);
  });
  document.addEventListener('mouseout', function (e) {
    var link = e.target && e.target.closest ? e.target.closest('a.verse') : null;
    if (link && currentLink === link) scheduleClose();
  });
  /* Tastatur: Fokus auf einer Zitation zeigt ebenfalls das Popup */
  document.addEventListener('focusin', function (e) {
    var link = e.target && e.target.closest ? e.target.closest('a.verse') : null;
    if (link) show(link);
  });
  document.addEventListener('focusout', scheduleClose);
  popup.addEventListener('mouseenter', cancelClose);
  popup.addEventListener('mouseleave', scheduleClose);
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') hide();
  });
  window.addEventListener('resize', hide);

})();
