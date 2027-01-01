// Match tools/build_diff.py so a comparison reads the same at either URL.
(() => {
  const heading = text => /^\d+\. /.test(text);
  function paragraphs(source) {
    const text = source.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n').replace(/^# .*(?:\n|$)/, '');
    return text.split(/\n\s*\n/).flatMap(group => {
      const block = group.trim();
      const split = block.indexOf('\n');
      return heading(block) && split >= 0
        ? [block.slice(0, split).trim(), block.slice(split).trim()] : [block];
    }).filter(Boolean);
  }

  function words(text) {
    const counts = new Map();
    const tokens = text.toLowerCase().match(/\p{L}+/gu) || [];
    for (const word of tokens) counts.set(word, (counts.get(word) || 0) + 1);
    return { counts, size: tokens.length, heading: heading(text) };
  }

  // Highest-scoring sequence of paragraph pairs, keeping their original order.
  function align(before, after) {
    const left = before.map(words), right = after.map(words);
    const steps = [];
    let previous = new Float64Array(right.length + 1);
    for (const a of left) {
      const row = new Float64Array(right.length + 1);
      const step = new Uint8Array(right.length);
      right.forEach((b, j) => {
        row[j + 1] = Math.max(row[j], previous[j + 1]);
        step[j] = row[j] >= previous[j + 1] ? 1 : 0;
        if (a.heading !== b.heading) return;
        let shared = 0;
        for (const [word, count] of a.counts) shared += Math.min(count, b.counts.get(word) || 0);
        const score = 2 * shared / Math.max(1, a.size + b.size);
        if (score >= .38 && previous[j] + score > row[j + 1]) {
          step[j] = 2;
          row[j + 1] = previous[j] + score;
        }
      });
      steps.push(step);
      previous = row;
    }
    const pairs = [];
    let i = left.length, j = right.length;
    while (i || j) {
      const step = !i ? 1 : !j ? 0 : steps[i - 1][j - 1];
      pairs.push([step === 1 ? '' : before[--i], step === 0 ? '' : after[--j]]);
    }
    return pairs.reverse();
  }

  // SequenceMatcher without autojunk. Split around the longest contiguous match.
  function inline(before, after) {
    const tokens = text => text.match(/\s+|[\p{L}\p{N}_]+|[^\s]/gu) || [];
    const a = tokens(before), b = tokens(after);
    const positions = new Map();
    b.forEach((word, j) => {
      if (!positions.has(word)) positions.set(word, []);
      positions.get(word).push(j);
    });
    const parts = [];
    function visit(start, end, from, to) {
      let x = start, y = from, best = 0, last = new Map();
      for (let i = start; i < end; i++) {
        const next = new Map();
        for (const j of positions.get(a[i]) || []) {
          if (j < from) continue;
          if (j >= to) break;
          const size = (last.get(j - 1) || 0) + 1;
          next.set(j, size);
          if (size > best) {
            best = size;
            x = i + 1 - size;
            y = j + 1 - size;
          }
        }
        last = next;
      }
      if (!best) {
        if (start < end) parts.push(['del', a.slice(start, end).join('')]);
        if (start < end && from < to) parts.push(['span', ' → ']);
        if (from < to) parts.push(['ins', b.slice(from, to).join('')]);
        return;
      }
      if (x > start || y > from) visit(start, x, from, y);
      parts.push(['', a.slice(x, x + best).join('')]);
      if (x + best < end || y + best < to) visit(x + best, end, y + best, to);
    }
    visit(0, a.length, 0, b.length);
    return parts;
  }

  function compare(oldText, newText) {
    return align(paragraphs(oldText), paragraphs(newText)).map(([a, b]) => ({
      tag: heading(a || b) ? 'h2' : 'p',
      status: a === b ? 'gleich' : !a ? 'ergänzt' : !b ? 'entfernt' : 'geändert',
      parts: a === b ? [['', a]] : inline(a, b)
    }));
  }

  if (typeof document === 'undefined') {
    module.exports = compare;
    return;
  }

  const find = selector => document.querySelector(selector);
  const form = find('.comparison .chooser');
  const { von, bis } = form.elements;
  const numbers = [...von.options].map(option => option.value);
  const filter = find('#changes-only');
  const stats = find('.stats');
  const text = find('.diff-text');
  const originals = find('#originals');
  const source = n => 'docs/revisions/rev' + n + '.md';
  let request;

  function render(rows) {
    const counts = { ergänzt: 0, entfernt: 0, geändert: 0, gleich: 0 };
    const fragment = document.createDocumentFragment();
    for (const { tag, status, parts } of rows) {
      counts[status]++;
      const block = document.createElement(tag);
      if (status === 'gleich') block.className = 'equal';
      if (status === 'ergänzt' || status === 'entfernt') block.className = 'whole';
      for (const [type, value] of parts) {
        if (!type) {
          block.append(value);
          continue;
        }
        const element = document.createElement(type);
        element.textContent = value;
        if (type === 'span') {
          element.className = 'replacement';
          element.setAttribute('aria-hidden', 'true');
        }
        block.append(element);
      }
      fragment.append(block);
    }
    text.replaceChildren(fragment);
    stats.textContent = 'Absätze und Überschriften · ' +
      Object.entries(counts).map(([key, count]) => count + ' ' + key).join(' · ');
    find('.diff-tools').hidden = false;
    find('.filter').hidden = !counts.gleich;
    filter.dispatchEvent(new Event('change'));
  }

  async function update() {
    request?.abort();
    request = new AbortController();
    const { signal } = request;
    const url = new URL(location.href);
    const old = url.searchParams.get('von') ?? numbers.at(-2);
    const next = url.searchParams.get('bis') ?? numbers.at(-1);
    const valid = numbers.includes(old) && numbers.includes(next);
    von.value = valid ? old : numbers.at(-2);
    bis.value = valid ? next : numbers.at(-1);
    const title = valid ? 'Revision ' + old + ' → ' + next : 'Revisionen vergleichen';
    find('.comparison h1').textContent = title;
    document.title = title + ' · iBelieve';
    text.replaceChildren();
    originals.replaceChildren();
    find('.diff-tools').hidden = find('.empty').hidden = true;
    find('.fallback').hidden = false;
    if (!valid) {
      stats.textContent = 'Unbekannte Revision. Bitte wähle zwei verfügbare Fassungen.';
      return;
    }
    if (location.protocol === 'file:') {
      stats.textContent = 'Die freie Auswahl benötigt einen Webserver. Lokale Einzelvergleiche findest du im Versionsverlauf.';
      return;
    }
    stats.textContent = 'Fassungen werden geladen …';
    find('.fallback').hidden = true;
    for (const n of new Set([old, next])) {
      const link = document.createElement('a');
      link.href = source(n);
      link.textContent = 'Original der Revision ' + n;
      if (originals.childNodes.length) originals.append(' · ');
      originals.append(link);
    }
    try {
      const load = async n => {
        const response = await fetch(source(n), { signal, cache: 'no-cache' });
        if (!response.ok) throw new Error(response.status);
        return response.text();
      };
      const first = load(old);
      const sources = await Promise.all([first, old === next ? first : load(next)]);
      if (!signal.aborted) render(compare(...sources));
    } catch (error) {
      if (signal.aborted) return;
      stats.textContent = 'Vergleich nicht verfügbar. Bitte versuche es erneut.';
      find('.fallback').hidden = false;
    }
  }

  function select(event) {
    event.preventDefault();
    const url = new URL(location.href);
    url.searchParams.set('von', von.value);
    url.searchParams.set('bis', bis.value);
    if (url.href !== location.href) history.pushState(null, '', url);
    update();
  }
  form.addEventListener('change', select);
  form.addEventListener('submit', select);
  window.addEventListener('popstate', update);
  update();
})();
