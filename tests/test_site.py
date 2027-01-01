import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_diff
import build_site as site


class Links(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = []
        self.links = []
        self.feed(path.read_text("utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if "href" in attrs:
            self.links.append(urlsplit(attrs["href"]))


class Publication(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = site.passages()
        cls.history = json.loads((site.SOURCES / "history.json").read_text("utf-8"))

    def test_clean_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            for name in ("tools", "data", "docs"):
                shutil.copytree(ROOT / name, dest / name, ignore=shutil.ignore_patterns("__pycache__"))
            for name in ("reader.css", "reader.js", "compare.js"):
                shutil.copy(ROOT / name, dest)
            subprocess.run([sys.executable, "tools/build_site.py"], cwd=dest, check=True)
            self.assertEqual({p.name for p in dest.glob("*.html")},
                             {p.name for p in ROOT.glob("*.html")})
            for out in [*dest.glob("*.html"), dest / "versions.json"]:
                self.assertEqual(out.read_text("utf-8"), (ROOT / out.name).read_text("utf-8"), out.name)

    def test_dynamic_comparison(self):
        # Check paragraph alignment and every word against the static renderer.
        pairs = [(4, 7), (8, 9), (7, 4), (4, 4)]
        script = """
        const fs = require('node:fs');
        const compare = require('./compare.js');
        const read = n => fs.readFileSync('docs/revisions/rev' + n + '.md', 'utf8');
        console.log(JSON.stringify(JSON.parse(process.argv[1]).map(
            ([a, b]) => compare(read(a), read(b)))));
        """
        results = json.loads(subprocess.check_output(
            ["node", "-e", script, json.dumps(pairs)], cwd=ROOT))
        for pair, rows in zip(pairs, results):
            before, after = [build_diff.load(site.SOURCES / f"rev{n}.md") for n in pair]
            expected = list(build_diff.align(before, after))
            self.assertEqual(len(rows), len(expected))
            for (a, b), row in zip(expected, rows):
                self.assertEqual(row["tag"], "h2" if build_diff.heading(a or b) else "p")
                self.assertEqual(row["status"], "gleich" if a == b else
                                 "ergänzt" if not a else "entfernt" if not b else "geändert")
                html = "".join('<span class="replacement" aria-hidden="true"> → </span>'
                               if tag == "span" else f"<{tag}>{build_diff.escape(value)}</{tag}>"
                               if tag else build_diff.escape(value) for tag, value in row["parts"])
                self.assertEqual(html, build_diff.diff_inline(a, b))

    def test_links(self):
        pages = {p.name: Links(p) for p in ROOT.glob("*.html")}
        for name, page in pages.items():
            self.assertEqual(len(page.ids), len(set(page.ids)), name)
            for link in page.links:
                if link.scheme or link.netloc:
                    continue
                target = link.path or name
                self.assertTrue((ROOT / target).is_file(), (name, target))
                if link.fragment and target in pages:
                    self.assertIn(link.fragment, pages[target].ids, name)

    def test_design_system_matches_reader_navigation(self):
        def chapter_rows(filename):
            html = (ROOT / filename).read_text("utf-8")
            self.assertEqual(html.count('id="psalm-order"'), 1)
            return re.findall(r'<a href="[^"]*#(s\d+)"><span>(\d+)</span>([^<]+)'
                              r'<span class="toc-psalm" data-psalm="(\d+)">Ps (\d+)</span>', html)

        for home, design in [(site.GERMAN, site.DESIGN), (site.ENGLISH, site.DESIGN_EN)]:
            reader = chapter_rows(home)
            self.assertEqual(len(reader), 15)
            self.assertEqual(chapter_rows(design), reader)
            self.assertTrue(all(row[3] == row[4] for row in reader))
            header = (ROOT / design).read_text("utf-8").split("</header>", 1)[0]
            self.assertIn(f'href="{site.DESIGN}" lang="de"', header)
            self.assertIn(f'href="{site.DESIGN_EN}" lang="en"', header)
            self.assertIn(f'href="{home}" data-page="reader"', header)

    def test_published_anchors(self):
        for en in (False, True):
            for n in (8, 9):
                html = site.reader(n, en, [8, 9], self.catalog, self.history)
                ids = re.findall(r'<section class="chapter" id="(s\d+)"', html)
                self.assertEqual(ids[8:12], ["s12", "s9", "s10", "s11"])

    def test_invalid_chapters(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = (site.SOURCES / "rev9.md").read_text("utf-8")
            path = Path(tmp) / "rev10.md"
            with patch.object(site, "SOURCES", Path(tmp)):
                path.write_text(source, encoding="utf-8")
                html = site.reader(10, False, [8, 9, 10], self.catalog, {**self.history, "10": {}})
                ids = re.findall(r'<section class="chapter" id="(s\d+)"', html)
                self.assertEqual(ids[8:12], ["s12", "s9", "s10", "s11"])
                for content, mapping in [(source + "\n2. Duplicate\n", {}),
                                         (source, {"1": "s2"}), (source, {"16": "s1"})]:
                    path.write_text(content, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "Kapitel"):
                        site.reader(10, False, [8, 9, 10], self.catalog,
                                    {**self.history, "10": {"section_ids": mapping}})

    def test_invalid_reference_list(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(site, "ROOT", Path(tmp)):
            data = Path(tmp) / "data"
            data.mkdir()
            for label in ("Johannes 3,9–3", "Johannes 3,0", "Psalm 119,177"):
                (data / "references.json").write_text(json.dumps([label]), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, re.escape(label)):
                    site.passages()

    def test_references(self):
        self.assertIn('class="verse"', site.paragraph("(Judas 3)", False, self.catalog))
        self.assertNotIn('class="verse"', site.paragraph("(Babys)", False, self.catalog))
        for ref in ("Judas 99", "Johannes 3,999", "Römer 1:3"):
            with self.assertRaises(ValueError):
                site.paragraph(f"({ref})", False, self.catalog)

    def test_times_are_plain_text(self):
        for en, text in [(False, "(um 12:30 Uhr)"), (True, "(at 12:30)"),
                         (True, "(At 12:30)"), (False, "(12:30)")]:
            html = site.paragraph(text, en, self.catalog)
            self.assertIn(text, html)
            self.assertNotIn('class="verse"', html)
        html = site.paragraph("(At 12:30) (1 Peter 1:23)", True, self.catalog)
        self.assertEqual(html.count('class="verse"'), 1)

    def test_print(self):
        css = (ROOT / "reader.css").read_text("utf-8").rsplit("@media print", 1)[1]
        self.assertRegex(css, r'\.verse-col,\s*\.psalm-verse blockquote\s*\{\s*display: none')
        self.assertNotIn(":empty", css)

    def test_no_embedded_verses(self):
        for filename in (site.GERMAN, site.ENGLISH, site.DESIGN, site.DESIGN_EN):
            html = (ROOT / filename).read_text("utf-8")
            self.assertIn('class="preview"', html, filename)
            self.assertNotIn('class="vn"', html, filename)

    def test_redirect(self):
        index = (ROOT / "index.html").read_text("utf-8")
        script = re.search(r"<script>(.*?)</script>", index, re.S)[1]
        result = subprocess.check_output(["node", "-e", """
            const location = new URL('https://example.org/sub/?q=a+b&q=2&v=old#s12');
            location.replace = url => console.log(url);
        """ + script], text=True)
        version = json.loads((ROOT / "versions.json").read_text("utf-8"))[site.GERMAN]
        self.assertEqual(result.strip(), f"https://example.org/sub/{site.GERMAN}?q=a+b&q=2&v={version}#s12")


if __name__ == "__main__":
    unittest.main()
