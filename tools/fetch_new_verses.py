# -*- coding: utf-8 -*-
"""Fetch the NEW passages introduced in revision 2."""
import json, os, re, sys, time
from fetch_verses import VerseParser, fetch

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

SPEC = {
    'https://www.bibleserver.com/SLT/Johannes17:24':          ('Johannes 17,24', {24}),
    'https://www.bibleserver.com/SLT/1.Johannes4:8-10':       ('1. Johannes 4,8–10', {8, 9, 10}),
    'https://www.bibleserver.com/SLT/Epheser5:25-27':         ('Epheser 5,25–27', {25, 26, 27}),
    'https://www.bibleserver.com/SLT/Johannes10:16':          ('Johannes 10,16', {16}),
    'https://www.bibleserver.com/SLT/Epheser2:14-22':         ('Epheser 2,14–22', {14, 15, 16, 17, 18, 19, 20, 21, 22}),
    'https://www.bibleserver.com/SLT/1.Petrus2:5':            ('1. Petrus 2,5', {5}),
    'https://www.bibleserver.com/SLT/1.Timotheus3:1-13':      ('1. Timotheus 3,1–13', set(range(1, 14))),
    'https://www.bibleserver.com/SLT/Titus1:5-9':             ('Titus 1,5–9', {5, 6, 7, 8, 9}),
    'https://www.bibleserver.com/SLT/Matthäus28:19':          ('Matthäus 28,19', {19}),
    'https://www.bibleserver.com/SLT/1.Korinther11:23-26':    ('1. Korinther 11,23–26', {23, 24, 25, 26}),
    'https://www.bibleserver.com/SLT/Apostelgeschichte2:42':  ('Apostelgeschichte 2,42', {42}),
    'https://www.bibleserver.com/SLT/Matthäus28:18-20':       ('Matthäus 28,18–20', {18, 19, 20}),
    'https://www.bibleserver.com/SLT/Matthäus22:14':          ('Matthäus 22,14', {14}),
    'https://www.bibleserver.com/SLT/1.Timotheus2:4':         ('1. Timotheus 2,4', {4}),
    'https://www.bibleserver.com/SLT/2.Petrus3:9':            ('2. Petrus 3,9', {9}),
    'https://www.bibleserver.com/SLT/Jesaja42:1':             ('Jesaja 42,1', {1}),
    'https://www.bibleserver.com/SLT/Römer8:28-30':           ('Römer 8,28–30', {28, 29, 30}),
    'https://www.bibleserver.com/SLT/1.Mose3:15':             ('1. Mose 3,15', {15}),
    'https://www.bibleserver.com/SLT/1.Mose4:4-7':            ('1. Mose 4,4–7', {4, 5, 6, 7}),
    'https://www.bibleserver.com/SLT/1.Mose9:5-6':            ('1. Mose 9,5–6', {5, 6}),
    'https://www.bibleserver.com/SLT/1.Mose12:1-3':           ('1. Mose 12,1–3', {1, 2, 3}),
    'https://www.bibleserver.com/SLT/Römer2:14-15':           ('Römer 2,14–15', {14, 15}),
    'https://www.bibleserver.com/SLT/Römer5:13-14':           ('Römer 5,13–14', {13, 14}),
    'https://www.bibleserver.com/SLT/2.Mose19:5-6':           ('2. Mose 19,5–6', {5, 6}),
    'https://www.bibleserver.com/SLT/3.Mose18:5':             ('3. Mose 18,5', {5}),
    'https://www.bibleserver.com/SLT/1.Mose15:6':             ('1. Mose 15,6', {6}),
    'https://www.bibleserver.com/SLT/Hebräer11:4-13':         ('Hebräer 11,4–13', set(range(4, 14))),
    'https://www.bibleserver.com/SLT/Hebräer11:39-40':        ('Hebräer 11,39–40', {39, 40}),
    'https://www.bibleserver.com/SLT/Römer2:12-16':           ('Römer 2,12–16', {12, 13, 14, 15, 16}),
}


def main():
    out = {}
    for i, (url, (label, wanted)) in enumerate(SPEC.items(), 1):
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
            print(f'[{i}/{len(SPEC)}] {"OK" if not missing else "MISSING " + str(sorted(missing))}  {label}  ({len(verses)} verses)', flush=True)
        except Exception as e:                      # noqa: BLE001
            out[url] = {'label': label, 'verses': [], 'missing': sorted(wanted), 'error': str(e)}
            print(f'[{i}/{len(SPEC)}] FAIL  {label}  {e}', flush=True)
        time.sleep(0.7)

    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'), exist_ok=True)
    out_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'verses2.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    bad = [v['label'] for v in out.values() if v['missing'] or 'error' in v]
    print(f'DONE. {len(out)} passages, {len(bad)} incomplete: {bad}', flush=True)


if __name__ == '__main__':
    main()
