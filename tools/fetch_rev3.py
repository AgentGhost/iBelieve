# -*- coding: utf-8 -*-
"""Fetch the NEW passages introduced in revision 3."""
import json, os, re, sys, time
from fetch_verses import VerseParser, fetch

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Every German citation label in docs/revisions/rev3.md that is not yet in
# data/verses.json or data/verses2.json. URL and wanted verses are derived
# from the label; OVERRIDES handles labels whose printed form does not map
# directly onto a bibleserver chapter:verse URL.
LABELS = [
    '2. Timotheus 3,16–17', '2. Petrus 1,20–21', '1. Korinther 2,13',
    'Psalm 119,160', 'Matthäus 5,18', 'Johannes 10,35', 'Johannes 17,17',
    'Judas 3', 'Offenbarung 22,18–19', '5. Mose 6,4',
    '1. Johannes 4,8.16', '1. Mose 1,1.31', '1. Mose 2,1–3',
    '2. Mose 20,11', 'Hebräer 11,3', '1. Mose 1,26–27',
    '1. Mose 2,7.18–24', 'Johannes 3,16', '1. Johannes 4,9–10',
    'Römer 3,10–12', 'Epheser 2,1–3', '2. Korinther 4,6', 'Johannes 12,32',
    'Apostelgeschichte 17,30', '1. Thessalonicher 1,9', 'Römer 10,9–10',
    'Epheser 2,8–9', 'Titus 3,5', 'Kolosser 2,9–10', 'Epheser 1,3',
    '2. Petrus 1,3', 'Römer 3,24.28', '1. Petrus 1,23', 'Römer 8,9',
    '1. Korinther 6,19', 'Epheser 1,13–14', '2. Timotheus 2,13',
    '1. Johannes 5,13', 'Römer 7,18–25', 'Galater 5,16–17',
    'Philipper 3,12–14', '1. Johannes 1,8–10', 'Apostelgeschichte 14,23',
    'Apostelgeschichte 2,41', 'Römer 6,3–4', '2. Korinther 12,12',
    'Epheser 2,20', 'Hebräer 2,3–4', '1. Korinther 13,8–10',
    '1. Korinther 14,19.26.33.40', '1. Thessalonicher 5,6.21',
    '1. Johannes 4,1', 'Hesekiel 18,23', 'Hesekiel 33,11',
    'Matthäus 12,18', '1. Petrus 2,4.6', '1. Petrus 1,1–2', 'Römer 3,23',
    'Römer 1,19–20', 'Johannes 14,1–3', '1. Korinther 3,12–15',
    '2. Korinther 5,10', '1. Thessalonicher 1,10',
    '1. Thessalonicher 4,13–18', 'Offenbarung 3,10', 'Offenbarung 19,7–9',
    'Sacharja 14,4–9', 'Lukas 1,32–33', 'Römer 11,25–27',
    'Offenbarung 20,7–15',
]

# Jude is a single-chapter book: the printed "Judas 3" is chapter 1, verse 3.
OVERRIDES = {
    'Judas 3': 'https://www.bibleserver.com/SLT/Judas1:3',
}


def parse(label):
    """Label -> (url book part, chapter, wanted verse numbers)."""
    m = re.match(r"^(.*) (\d+),(.+)$", label)
    if m:
        book, chapter, verses = m.group(1), m.group(2), m.group(3)
        wanted = set()
        for token in verses.split('.'):
            if '–' in token:
                a, b = token.split('–')
                wanted.update(range(int(a), int(b) + 1))
            else:
                wanted.add(int(token))
        span = f'{min(wanted)}-{max(wanted)}' if len(wanted) > 1 else str(next(iter(wanted)))
        url = f'https://www.bibleserver.com/SLT/{book.replace(" ", "")}{chapter}:{span}'
        return url, wanted
    m = re.match(r"^(.*) (\d+)$", label)       # e.g. "Judas 3"
    if m:
        book, chapter = m.group(1), m.group(2)
        url = f'https://www.bibleserver.com/SLT/{book.replace(" ", "")}{chapter}'
        return url, {int(chapter)}
    raise ValueError(f'unparsable label: {label}')


def main():
    out = {}
    for i, label in enumerate(LABELS, 1):
        if label in OVERRIDES:
            url = OVERRIDES[label]
            wanted = {int(re.search(r':(\d+)$', url).group(1))}
        else:
            url, wanted = parse(label)
        try:
            page = fetch(url)
            p = VerseParser()
            p.feed(page)
            verses = []
            for v in p.verses:
                n = v['n'].strip()
                t = re.sub(r'\s+', ' ', v['t']).strip()
                t = re.sub(r'\[\d+\]', '', t)
                t = re.sub(r'\s+([,.;:!?])', r'\1', t)
                if n.isdigit() and int(n) in wanted and t:
                    verses.append({'n': int(n), 't': t})
            missing = wanted - {v['n'] for v in verses}
            out[url] = {'label': label, 'verses': verses, 'missing': sorted(missing)}
            print(f'[{i}/{len(LABELS)}] {"OK" if not missing else "MISSING " + str(sorted(missing))}  {label}  ({len(verses)} verses)', flush=True)
        except Exception as e:                      # noqa: BLE001
            out[url] = {'label': label, 'verses': [], 'missing': sorted(wanted), 'error': str(e)}
            print(f'[{i}/{len(LABELS)}] FAIL  {label}  {e}', flush=True)
        time.sleep(0.7)

    out_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'verses3.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    bad = [v['label'] for v in out.values() if v['missing'] or 'error' in v]
    print(f'DONE. {len(out)} passages, {len(bad)} incomplete: {bad}', flush=True)


if __name__ == '__main__':
    main()
