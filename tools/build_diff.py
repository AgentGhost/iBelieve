# -*- coding: utf-8 -*-
"""Generate word-level comparisons of successive German revisions."""
import html as htmllib
from pathlib import Path
import os
import re

from difflib import SequenceMatcher



REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, 'glaubensgrundlagen-diff.html')

TOKEN_RE = re.compile(r'\s+|\d+|[^\W\d_]+|[^\w]|\w', re.UNICODE)


def load(path):
    text = open(path, encoding='utf-8').read()
    # drop the "# Revision …" title line
    lines = text.split('\n')
    if lines and lines[0].startswith('# '):
        lines = lines[1:]
    paras = [p.strip() for p in '\n'.join(lines).split('\n\n') if p.strip()]
    return paras


def diff_inline(p1, p2):
    t1, t2 = TOKEN_RE.findall(p1), TOKEN_RE.findall(p2)
    sm = SequenceMatcher(None, t1, t2, autojunk=False)
    out = []
    esc = htmllib.escape
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            out.append(esc(''.join(t1[i1:i2])))
        elif tag == 'delete':
            out.append('<del>' + esc(''.join(t1[i1:i2])) + '</del>')
        elif tag == 'insert':
            out.append('<ins>' + esc(''.join(t2[j1:j2])) + '</ins>')
        else:
            out.append('<del>' + esc(''.join(t1[i1:i2])) + '</del>')
            out.append('<ins>' + esc(''.join(t2[j1:j2])) + '</ins>')
    return ''.join(out)


def build(old, new, output):
    p1, p2 = load(Path(REPO) / f'docs/revisions/rev{old}.md'), load(Path(REPO) / f'docs/revisions/rev{new}.md')
    sm = SequenceMatcher(None, p1, p2, autojunk=False)
    body, n_add, n_del, n_chg = [], 0, 0, 0
    esc = htmllib.escape
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for p in p2[j1:j2]:
                body.append(f'<p class="d-para">{esc(p)}</p>')
        elif tag == 'delete':
            n_del += i2 - i1
            body.append('<del class="d-block">' + esc('\n\n'.join(p1[i1:i2])) + '</del>')
        elif tag == 'insert':
            n_add += j2 - j1
            body.append('<ins class="d-block">' + esc('\n\n'.join(p2[j1:j2])) + '</ins>')
        else:
            a, b = p1[i1:i2], p2[j1:j2]
            for k in range(min(len(a), len(b))):
                n_chg += 1
                body.append(f'<p class="d-para">{diff_inline(a[k], b[k])}</p>')
            if len(a) > len(b):
                n_del += len(a) - len(b)
                body.append('<del class="d-block">' + esc('\n\n'.join(a[len(b):])) + '</del>')
            if len(b) > len(a):
                n_add += len(b) - len(a)
                body.append('<ins class="d-block">' + esc('\n\n'.join(b[len(a):])) + '</ins>')

    stats = (f'{n_add} Absätze ergänzt, {n_del} entfernt, '
             f'{n_chg} geändert, '
             f'{sum(i2-i1 for tag, i1, i2, _, _ in sm.get_opcodes() if tag == "equal")} unverändert')

    page = (TEMPLATE.replace('{OLD}', str(old)).replace('{NEW}', str(new))
            .replace('<!--STATS-->', stats).replace('<!--BODY-->', '\n'.join(body)))
    with open(output, 'w', encoding='utf-8', newline='\n') as f:
        f.write(page)
    print(f'wrote {output}')
    print(f'paragraphs: rev{old}={len(p1)} rev{new}={len(p2)}; {stats}')


TEMPLATE = r'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Wort-für-Wort-Vergleich der Revisionen {OLD} und {NEW} der Glaubensgrundlagen.">
<meta name="color-scheme" content="light dark">
<title>Änderungen: Revision {OLD} → Revision {NEW} – Glaubensgrundlagen</title>
<style>
  :root {
    color-scheme: light;
    --bg: #ffffff; --fg: #1a1a1a; --muted: #3d3d3d;
    --link: #0b4f9e; --link-visited: #5b2d8e; --focus: #b34700;
    --border: #5a5a5a; --surface: #f2f2f2;
    --ins-bg: #d9f2e0; --ins-fg: #0b3d1f;
    --del-bg: #fbdcdc; --del-fg: #5c1010;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      color-scheme: dark;
      --bg: #121212; --fg: #eaeaea; --muted: #c5c5c5;
      --link: #a8d0ff; --link-visited: #d9c2ff; --focus: #ffb454;
      --border: #8a8a8a; --surface: #1e1e1e;
      --ins-bg: #10331f; --ins-fg: #a9f0c4;
      --del-bg: #3d1414; --del-fg: #ffb3b3;
    }
  }
  * { box-sizing: border-box; }
  html { -webkit-text-size-adjust: 100%; }
  body {
    margin: 0; padding: 0 1.25rem 4rem;
    background: var(--bg); color: var(--fg);
    font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    font-size: 1.125rem; line-height: 1.65;
    hyphens: auto; -webkit-hyphens: auto; overflow-wrap: break-word;
  }
  header, main, footer { max-width: 52rem; margin-inline: auto; }
  header p, footer p { max-width: 44rem; }
  .skip-link {
    position: absolute; left: -9999px; top: 0;
    background: var(--fg); color: var(--bg);
    padding: 0.85rem 1.25rem; font-weight: 700; z-index: 100; text-decoration: none;
  }
  .skip-link:focus { left: 0; }
  :focus-visible { outline: 3px solid var(--focus); outline-offset: 3px; border-radius: 3px; }
  #inhalt:focus { outline: none; }
  h1 { font-size: clamp(1.6rem, 4.5vw, 2.2rem); line-height: 1.25; margin: 2rem 0 0.5rem; text-wrap: balance; }
  h2 { font-size: 1.25rem; margin: 2rem 0 0.75rem; }
  .subtitle { color: var(--muted); margin-top: 0; }
  a { color: var(--link); text-underline-offset: 3px; text-decoration-thickness: 2px; }
  a:visited { color: var(--link-visited); }
  a:hover, a:focus { text-decoration-thickness: 3px; }
  .back { display: inline-block; margin-top: 1.25rem; font-weight: 600; }
  .legend {
    background: var(--surface); border: 2px solid var(--border); border-radius: 10px;
    padding: 0.85rem 1rem; margin: 1.5rem 0; max-width: 44rem;
  }
  .legend .lg { padding: 0.1rem 0.3rem; border-radius: 4px; font-weight: 600; }
  .stats { color: var(--muted); font-size: 1rem; }
  .d-para { margin: 0.9rem 0; }
  ins, del { padding: 0.05em 0.15em; border-radius: 3px; text-decoration-thickness: 2px; }
  ins { background: var(--ins-bg); color: var(--ins-fg); text-decoration: underline; }
  del { background: var(--del-bg); color: var(--del-fg); text-decoration: line-through; }
  ins.d-block, del.d-block {
    display: block; padding: 0.75rem 1rem; margin: 1rem 0;
    border-radius: 8px; white-space: pre-wrap;
  }
  ins.d-block { border-left: 6px solid var(--ins-fg); }
  del.d-block { border-left: 6px solid var(--del-fg); }
  footer { margin-top: 3.5rem; border-top: 3px solid var(--border); padding-top: 1.25rem; font-size: 1rem; color: var(--muted); }
  footer p { margin: 0.4rem 0; }
  @media (prefers-contrast: more) {
    :root { --fg: #000; --muted: #000; --link: #0000cc; --border: #000; --ins-fg: #000; --del-fg: #000; }
    @media (prefers-color-scheme: dark) {
      :root { --fg: #fff; --muted: #fff; --link: #fff; --border: #fff; --ins-fg: #fff; --del-fg: #fff; }
    }
    ins, del { border: 1px solid currentColor; }
  }
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation: none !important; transition: none !important; }
  }
  @media print {
    :root { --bg: #fff; --fg: #000; --muted: #000; --link: #000; --border: #000; --surface: #fff;
            --ins-bg: #fff; --ins-fg: #000; --del-bg: #fff; --del-fg: #000; }
    body { font-size: 12pt; padding: 0; }
    .skip-link, .back { display: none; }
    ins, del { background: transparent !important; color: #000 !important; }
    ins.d-block::before { content: "[ergänzt] "; font-weight: 700; }
    del.d-block::before { content: "[entfernt] "; font-weight: 700; }
    @page { margin: 1.5cm; }
  }
</style>
<link rel="stylesheet" href="reader.css">
</head>
<body>

<a class="skip-link" href="#inhalt">Direkt zum Inhalt springen</a>

<header>
  <h1>Änderungen: Revision {OLD} → Revision {NEW}</h1>
  <p class="subtitle">Wort-für-Wort-Vergleich der Glaubensgrundlagen</p>
  <a class="back" href="glaubensgrundlagen.html">← Zurück zu den Glaubensgrundlagen</a>
  <p class="legend">
    <strong>Legende:</strong>
    <span class="lg"><ins>ergänzter Text</ins></span> – neu in Revision {NEW} ·
    <span class="lg"><del>entfernter Text</del></span> – nur in Revision {OLD} ·
    unmarkierter Text ist unverändert. Absatzweise eingefügte bzw. entfernte
    Passagen sind als eigener Block hervorgehoben.
  </p>
  <p class="stats"><!--STATS--></p>
</header>

<main id="inhalt" tabindex="-1">
<!--BODY-->
</main>

<footer>
  <p>
    <strong>Revisionen:</strong> Der vollständige Text jeder Fassung liegt in
    <a href="docs/revisions/rev{OLD}.md">docs/revisions/rev{OLD}.md</a> und
    <a href="docs/revisions/rev{NEW}.md">docs/revisions/rev{NEW}.md</a>.
    Bibeltexte (Schlachter 2000) sind auf der
    <a href="glaubensgrundlagen.html">Hauptseite</a> eingebettet.
  </p>
</footer>

</body>
</html>
'''

if __name__ == '__main__':
    revisions = sorted(int(p.stem[3:]) for p in (Path(REPO) / 'docs/revisions').glob('rev*.md') if p.stem[3:].isdigit())
    for old, new in zip(revisions, revisions[1:]):
        build(old, new, Path(REPO) / f'vergleich-{old}-{new}.html')
    build(*revisions[-2:], OUT)
