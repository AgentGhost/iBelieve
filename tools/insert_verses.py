# -*- coding: utf-8 -*-
"""Wrap every citing <p>/<li> of sections s1–s8 into a .block grid
(text left, embedded SLT verse texts right) and insert the scripture blocks."""
import html as htmllib
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML_PATH = os.path.join(REPO, 'glaubensgrundlagen.html')
VERSES_PATHS = [
    os.path.join(REPO, 'data', 'verses.json'),
    os.path.join(REPO, 'data', 'verses2.json'),
]

WRAP_START = '<div class="block"><div class="text">'
WRAP_MID = '</div><div class="verse-col">'
WRAP_END = '</div></div>'


def build_blockquote(url, label, verses):
    esc = htmllib.escape
    lines = [
        f'<blockquote class="scripture" aria-label="Bibeltext {esc(label)}">',
        f'  <p class="passage-ref"><a class="passage" href="{esc(url, quote=True)}">'
        f'{esc(label)}</a> <span class="sl">Schlachter 2000 · '
        f'<a href="{esc(url, quote=True)}">Kontext lesen</a></span></p>',
    ]
    for v in verses:
        lines.append(f'  <p class="verse-line"><span class="vn">{v["n"]}</span>'
                     f'{esc(v["t"])}</p>')
    lines.append('</blockquote>')
    return '\n'.join(lines)


def main():
    data = {}
    for path in VERSES_PATHS:
        with open(path, encoding='utf-8') as f:
            data.update(json.load(f))

    with open(HTML_PATH, encoding='utf-8') as f:
        doc = f.read()

    main_open = '<main id="inhalt" tabindex="-1">'
    verlauf = '<section id="verlauf"'
    i0 = doc.index(main_open) + len(main_open)
    i1 = doc.index(verlauf)
    scope = doc[i0:i1]

    transforms = []          # (start, end, new_html)
    for m in re.finditer(r'<(?:p|li)\b[^>]*>.*?</(?:p|li)>', scope, re.S):
        elem = m.group(0)
        hrefs = re.findall(r'href="(https://www\.bibleserver\.com/SLT/[^"]+)"', elem)
        ordered = []
        for h in hrefs:
            if h not in ordered:
                ordered.append(h)
        blocks = []
        for h in ordered:
            info = data.get(h)
            if not info or not info['verses']:
                print(f'  NO TEXT: {h}')
                continue
            blocks.append(build_blockquote(h, info['label'], info['verses']))
        verse_col = '\n'.join(blocks)

        if elem.startswith('<li'):
            gt = elem.index('>')
            open_tag = elem[:gt + 1]
            inner = elem[gt + 1:elem.rindex('</li>')]
            new = (open_tag + WRAP_START + inner + WRAP_MID +
                   ('\n' + verse_col + '\n' if verse_col else '') +
                   WRAP_END + '</li>')
        else:
            new = (WRAP_START + elem + WRAP_MID +
                   ('\n' + verse_col + '\n' if verse_col else '') +
                   WRAP_END)
        transforms.append((m.start(), m.end(), new))

    for start, end, new in reversed(transforms):
        scope = scope[:start] + new + scope[end:]

    doc = doc[:i0] + scope + doc[i1:]

    with open(HTML_PATH, 'w', encoding='utf-8', newline='\n') as f:
        f.write(doc)

    n_blocks = doc.count('<blockquote class="scripture"')
    n_wrapped = doc.count('<div class="block">')
    print(f'wrapped {n_wrapped} elements, {n_blocks} blockquotes total')


if __name__ == '__main__':
    main()
