# -*- coding: utf-8 -*-
"""Fetch all requested SLT passages from ERF Bibleserver and parse verse texts."""
import json, os, re, sys, time, urllib.request, urllib.parse
from html.parser import HTMLParser

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/124.0 Safari/537.36')

# url -> (display label, set of wanted verse numbers)
SPEC = {
    'https://www.bibleserver.com/SLT/Hebräer9:12':        ('Hebräer 9,12', {12}),
    'https://www.bibleserver.com/SLT/Hebräer10:10':       ('Hebräer 10,10', {10}),
    'https://www.bibleserver.com/SLT/2.Korinther5:19':    ('2. Korinther 5,19', {19}),
    'https://www.bibleserver.com/SLT/1.Johannes2:2':      ('1. Johannes 2,2', {2}),
    'https://www.bibleserver.com/SLT/Römer1':             ('Römer 1,1–4.16', {1, 2, 3, 4, 16}),
    'https://www.bibleserver.com/SLT/1.Korinther15:1-4':  ('1. Korinther 15,1–4', {1, 2, 3, 4}),
    'https://www.bibleserver.com/SLT/Johannes16:8-11':    ('Johannes 16,8–11', {8, 9, 10, 11}),
    'https://www.bibleserver.com/SLT/Römer10:17':         ('Römer 10,17', {17}),
    'https://www.bibleserver.com/SLT/Apostelgeschichte26:18': ('Apostelgeschichte 26,18', {18}),
    'https://www.bibleserver.com/SLT/Apostelgeschichte7:51':  ('Apostelgeschichte 7,51', {51}),
    'https://www.bibleserver.com/SLT/Johannes12:48':      ('Johannes 12,48', {48}),
    'https://www.bibleserver.com/SLT/Apostelgeschichte3:19':  ('Apostelgeschichte 3,19', {19}),
    'https://www.bibleserver.com/SLT/Apostelgeschichte16:31': ('Apostelgeschichte 16,31', {31}),
    'https://www.bibleserver.com/SLT/Johannes1:12':       ('Johannes 1,12', {12}),
    'https://www.bibleserver.com/SLT/Johannes1:13':       ('Johannes 1,13', {13}),
    'https://www.bibleserver.com/SLT/Johannes3:5':        ('Johannes 3,5', {5}),
    'https://www.bibleserver.com/SLT/1.Korinther12:13':   ('1. Korinther 12,13', {13}),
    'https://www.bibleserver.com/SLT/Epheser1:22-23':     ('Epheser 1,22–23', {22, 23}),
    'https://www.bibleserver.com/SLT/Johannes10':         ('Johannes 10,16.27–28', {16, 27, 28}),
    'https://www.bibleserver.com/SLT/Johannes10:28-29':   ('Johannes 10,28–29', {28, 29}),
    'https://www.bibleserver.com/SLT/Epheser1:13':        ('Epheser 1,13', {13}),
    'https://www.bibleserver.com/SLT/Epheser4:30':        ('Epheser 4,30', {30}),
    'https://www.bibleserver.com/SLT/Römer8:16':          ('Römer 8,16', {16}),
    'https://www.bibleserver.com/SLT/2.Korinther13:5':    ('2. Korinther 13,5', {5}),
    'https://www.bibleserver.com/SLT/2.Korinther5:17':    ('2. Korinther 5,17', {17}),
    'https://www.bibleserver.com/SLT/Römer8:29':          ('Römer 8,29', {29}),
    'https://www.bibleserver.com/SLT/Epheser2:10':        ('Epheser 2,10', {10}),
    'https://www.bibleserver.com/SLT/1.Petrus2:4':        ('1. Petrus 2,4', {4}),
    'https://www.bibleserver.com/SLT/Epheser1:6':         ('Epheser 1,6', {6}),
    'https://www.bibleserver.com/SLT/Epheser1:4':         ('Epheser 1,4', {4}),
    'https://www.bibleserver.com/SLT/Römer5':             ('Römer 5,12.19', {12, 19}),
    'https://www.bibleserver.com/SLT/Matthäus25:46':      ('Matthäus 25,46', {46}),
    'https://www.bibleserver.com/SLT/2.Thessalonicher1:9':('2. Thessalonicher 1,9', {9}),
    'https://www.bibleserver.com/SLT/Offenbarung20:15':   ('Offenbarung 20,15', {15}),
    'https://www.bibleserver.com/SLT/Römer1:20':          ('Römer 1,20', {20}),
    'https://www.bibleserver.com/SLT/Römer2:14-16':       ('Römer 2,14–16', {14, 15, 16}),
    'https://www.bibleserver.com/SLT/Römer4:3':           ('Römer 4,3', {3}),
    'https://www.bibleserver.com/SLT/Daniel12:2-3':       ('Daniel 12,2–3', {2, 3}),
    'https://www.bibleserver.com/SLT/Matthäus19:14':      ('Matthäus 19,14', {14}),
    'https://www.bibleserver.com/SLT/Matthäus18:10':      ('Matthäus 18,10', {10}),
    'https://www.bibleserver.com/SLT/2.Samuel12:23':      ('2. Samuel 12,23', {23}),
    'https://www.bibleserver.com/SLT/Apostelgeschichte1:11': ('Apostelgeschichte 1,11', {11}),
    'https://www.bibleserver.com/SLT/1.Korinther15:51-52':('1. Korinther 15,51–52', {51, 52}),
    'https://www.bibleserver.com/SLT/1.Thessalonicher4:16-17': ('1. Thessalonicher 4,16–17', {16, 17}),
    'https://www.bibleserver.com/SLT/Jesaja2:2-4':        ('Jesaja 2,2–4', {2, 3, 4}),
    'https://www.bibleserver.com/SLT/Offenbarung19:11-16':('Offenbarung 19,11–16', {11, 12, 13, 14, 15, 16}),
    'https://www.bibleserver.com/SLT/Offenbarung20:1-6':  ('Offenbarung 20,1–6', {1, 2, 3, 4, 5, 6}),
    'https://www.bibleserver.com/SLT/2.Petrus3:13':       ('2. Petrus 3,13', {13}),
    'https://www.bibleserver.com/SLT/Offenbarung20:11-15':('Offenbarung 20,11–15', {11, 12, 13, 14, 15}),
    'https://www.bibleserver.com/SLT/Offenbarung21:1-5':  ('Offenbarung 21,1–5', {1, 2, 3, 4, 5}),
}


class VerseParser(HTMLParser):
    """Extract (number, text) for every span.verse on an ERF Bibleserver page."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.verses = []
        self.cur = None
        self.mode = None      # 'number' | 'content' | None
        self.depth = 0
        self.buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get('class') or '').split()
        if tag == 'span':
            vid = a.get('id') or ''
            if vid.startswith('v_') and 'verse' in cls:
                self._flush()
                self.cur = {'n': '', 't': ''}
                self.verses.append(self.cur)
                self.mode = None
                return
            if self.cur is not None:
                if 'verse-references' in cls:
                    if self.mode == 'content':
                        self._flush()
                    self.mode = None
                    return
                if self.mode is None and 'verse-number' in cls:
                    self.mode, self.depth, self.buf = 'number', 1, []
                    return
                if self.mode is None and 'verse-content' in cls:
                    self.mode, self.depth, self.buf = 'content', 1, []
                    return
                if self.mode:
                    self.depth += 1

    def handle_endtag(self, tag):
        if self.mode and tag == 'span':
            self.depth -= 1
            if self.depth <= 0:
                self._flush()

    def handle_data(self, data):
        if self.mode:
            self.buf.append(data)

    def _flush(self):
        if self.cur is not None and self.mode:
            text = re.sub(r'\s+', ' ', ''.join(self.buf)).strip()
            if self.mode == 'number':
                if text:
                    self.cur['n'] = text
            else:
                self.cur['t'] = text
        self.mode = None
        self.buf = []


def fetch(url, tries=4):
    q = urllib.parse.quote(url, safe=':/?=&%#')
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(q, headers={
                'User-Agent': UA, 'Accept-Language': 'de,en;q=0.8'})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode('utf-8', 'replace')
        except Exception as e:                      # noqa: BLE001
            last = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(f'fetch failed: {last}')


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
                t = re.sub(r'\[\d+\]', '', t)          # drop footnote markers
                t = re.sub(r'\s+([,.;:!?])', r'\1', t)
                if not n or not t:
                    continue
                if n.isdigit() and int(n) in wanted:
                    verses.append({'n': int(n), 't': t})
            missing = wanted - {v['n'] for v in verses}
            out[url] = {'label': label, 'verses': verses,
                        'missing': sorted(missing)}
            status = 'OK' if not missing else f'MISSING {sorted(missing)}'
            print(f'[{i}/{len(SPEC)}] {status}  {label}  ({len(verses)} verses)', flush=True)
        except Exception as e:                      # noqa: BLE001
            out[url] = {'label': label, 'verses': [], 'missing': sorted(wanted),
                        'error': str(e)}
            print(f'[{i}/{len(SPEC)}] FAIL  {label}  {e}', flush=True)
        time.sleep(0.7)

    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'), exist_ok=True)
    out_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'verses.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    bad = [v['label'] for v in out.values() if v['missing'] or 'error' in v]
    print(f'DONE. {len(out)} passages, {len(bad)} incomplete: {bad}', flush=True)


if __name__ == '__main__':
    main()
