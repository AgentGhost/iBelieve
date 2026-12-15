"""Build both static readers and the revision archive from local sources."""
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urlencode

from build_diff import build as build_diff
from ui import (ENGLISH, GERMAN, copy_link, date_label, hero, icon, page,
                revision_row, sidebar, reading_controls)
from design_system import design_page

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "docs/revisions"
REFERENCE = re.compile(r"(?:[1-3] )?[A-Z][a-z]+ \d+:\d+(?:[–,]\d+)*")


def passages():
    result = {}
    for path in sorted((ROOT / "data").glob("verses*.json")):
        for url, entry in json.loads(path.read_text("utf-8-sig")).items():
            result[entry["label"]] = (url, entry["verses"])
    return result


def german_refs(group, catalog):
    book = ""
    refs = []
    for part in group.split("; "):
        label = f"{book} {part}" if re.match(r"^\d+,", part) else part
        if label not in catalog and "." in label:
            # One printed citation can span two cached ranges in the same chapter.
            first, last = label.rsplit(".", 1)
            labels = [first, first.split(",")[0] + "," + last]
        else:
            labels = [label]
        for label in labels:
            if label not in catalog:
                raise ValueError(f"Bibelstelle fehlt im lokalen Bestand: {label}")
            url, verses = catalog[label]
            refs.append((label, url, verses))
        book = re.sub(r" \d+,.*$", "", label)
    return refs


def nkjv_preview(label):
    # Request individual verse previews so long and non-contiguous ranges stay complete.
    chapter, ranges = label.split(":")
    numbers = []
    for part in ranges.split(","):
        bounds = [int(n) for n in part.split("–")]
        if len(bounds) > 2 or not 1 <= bounds[0] <= bounds[-1] <= 176:
            raise ValueError(f"Invalid verse range: {label}")
        numbers.extend(range(bounds[0], bounds[-1] + 1))
    verses = " ".join(map(str, numbers))
    return f'<div class="nkjv" data-chapter="{escape(chapter)}" data-verses="{verses}"></div>'


def verse_card(label, href, verses, english):
    version = "NKJV" if english else "SLT"
    if english:
        lines = nkjv_preview(label)
    else:
        lines = "".join(f'<p><span class="vn">{v["n"]}</span>{escape(v["t"])}</p>' for v in verses)
    action = "Bible Gateway" if english else "Kontext lesen"
    return f"""<blockquote class="scripture">
      <div class="passage-ref">{icon("book")}<a class="passage" href="{href}">{escape(label)}</a>
      <span class="badge">{version}</span>
      <a class="context" href="{href}">{action}{icon("external")}</a></div>
      {lines}
    </blockquote>"""


def paragraph(text, english, catalog):
    cards = []
    def citation(match):
        group = match[1]
        if english:
            labels = group.split("; ")
            if not all(REFERENCE.fullmatch(label) for label in labels):
                if re.search(r"\d+:\d+", group):
                    raise ValueError(f"Unrecognized reference: {group}")
                return escape(match[0])
            refs = [(label.replace(",", ", "), "https://www.biblegateway.com/passage/?" + urlencode(
                {"search": label.replace("–", "-"), "version": "NKJV"}), []) for label in labels]
        else:
            if not re.search(r"\d+,\d+", group):
                return escape(match[0])
            refs = german_refs(group, catalog)
        links = []
        for label, url, verses in refs:
            href = escape(url, quote=True)
            links.append(f'<a class="verse" href="{href}">{escape(label)}</a>')
            cards.append(verse_card(label, href, verses, english))
        return "(" + "; ".join(links) + ")"
    pieces = re.split(r"(\([^()]*\))", text)
    prose = "".join(citation(re.fullmatch(r"\((.*)\)", part)) if part.startswith("(") else escape(part) for part in pieces)
    notes = '<div class="verse-col">' + "".join(cards) + "</div>" if cards else ""
    return f'<div class="block"><p class="text">{prose}</p>{notes}</div>'


def section_body(body, revision, number, en, catalog):
    blocks = []
    listing = False
    for i, para in enumerate(re.split(r"\n\s*\n", body.strip())):
        # The original German sources predate explicit Markdown list markers.
        legacy = not en and revision == 2 and (number == "7" or (number in {"2", "3", "4"} and i > 0))
        item = legacy or para.startswith("- ")
        if item != listing:
            blocks.append('<ul class="points">' if item else "</ul>")
            listing = item
        block = paragraph(para.removeprefix("- "), en, catalog)
        blocks.append(f"<li>{block}</li>" if item else block)
    if listing:
        blocks.append("</ul>")
    return "\n".join(blocks)


# Published chapter anchors, independent of the order in the confession.
ASCENTS = [
    ("s1", 2, "Wahrheit und Lüge", "Truth and lies"),
    ("s2", 2, "Hilfe vom Schöpfer", "Help from the Creator"),
    ("s13", 5, "Recht und Ordnung", "Justice and order"),
    ("s7", 3, "Die Bitte um Gnade", "A plea for grace"),
    ("s5", 7, "Aus der Schlinge befreit", "Freed from the snare"),
    ("s8", 1, "Geborgen wie der Zion", "Secure like Mount Zion"),
    ("s6", 5, "Saat und Ernte", "Sowing and reaping"),
    ("s3", 1, "Der Herr baut das Haus", "The Lord builds the house"),
    ("s9", 1, "Auf Gottes Wegen", "Walking in God’s ways"),
    ("s4", 4, "Zerbrochene Fesseln", "Broken bonds"),
    ("s14", 4, "Vergebung bei Gott", "Forgiveness with God"),
    ("s12", 2, "Vertrauen wie ein Kind", "Trust like a child"),
    ("s10", 13, "Gottes Wohnung", "God’s dwelling place"),
    ("s11", 1, "Eintracht unter Brüdern", "Living in unity"),
    ("s15", 2, "Anbetung", "Worship"),
]
GROUPS = [
    ("Aus der Fremde zu Gott", "From exile to God"),
    ("Von der Not zur Geborgenheit", "From distress to safety"),
    ("Von der Erneuerung zum Segen", "From renewal to blessing"),
    ("Von der Bedrängnis zur Ruhe", "From affliction to rest"),
    ("Von der Verheißung zur Anbetung", "From promise to worship"),
]


def psalm_card(index, en, catalog, *, example=False):
    target, verse, de_title, en_title = ASCENTS[index]
    psalm = 120 + index
    if en:
        url = f"https://www.biblegateway.com/passage/?search=Psalm+{psalm}&amp;version=NKJV"
        text = nkjv_preview(f"Psalm {psalm}:{verse}")
    else:
        url = f"https://www.bibleserver.com/SLT/Psalm{psalm}"
        text = escape(catalog[f"Psalm {psalm},{verse}"][1][0]["t"])
    explore = "All 15 Songs of Ascent" if en else "Alle 15 Stufenpsalmen"
    action = "" if example else f'<button hidden aria-haspopup="dialog" class="explore">{icon("list")}{explore}</button>'
    return f"""<aside class="psalm" data-psalm="{psalm}" aria-label="Psalm {psalm}">
        <div class="psalm-verse">
          <a class="psalm-source" href="{url}" target="_blank" rel="noopener">Psalm {psalm}{':' if en else ','}{verse} · {'NKJV' if en else 'SLT'} {icon('external')}</a>
          <h3>{escape(en_title if en else de_title)}</h3>
          <blockquote>{text}</blockquote>
        </div>
      {action}</aside>"""


def psalm_reader(en):
    groups = "".join(f'<section><h3>{group[en]}</h3></section>' for group in GROUPS)
    return f"""<dialog class="psalm-reader" aria-labelledby="psalm-title">
      <header><h2 id="psalm-title">{'Songs of Ascent' if en else 'Stufenpsalmen'}</h2>
        <form method="dialog"><button class="tool" aria-label="{'Close' if en else 'Schließen'}" autofocus>×</button></form>
      </header>
      <div class="psalm-scroll" tabindex="0">{groups}</div>
    </dialog>"""


def reader(revision, en, revisions, catalog, metadata):
    source = SOURCES / f'rev{revision}{".en" if en else ""}.md'
    content = source.read_text("utf-8-sig").split("\n", 1)[1]
    chunks = re.split(r"^(\d+)\. ([^\n]+)$", content, flags=re.M)
    sections, toc = [], []
    entry = metadata.get(str(revision), {})
    motifs = {row[0]: i for i, row in enumerate(ASCENTS)}
    short_titles = entry.get("contents_en" if en else "contents_de", {})
    for number, title, body in zip(chunks[1::3], chunks[2::3], chunks[3::3]):
        # Keep published chapter links intact when sections change position.
        section_id = entry.get("section_ids", {}).get(number, f"s{number}")
        prefix = number.zfill(2)
        toc.append((section_id, short_titles.get(number, title), prefix))
        blocks = section_body(body, revision, number, en, catalog)
        sections.append(f"""<section class="chapter" id="{section_id}">
          <div class="chapter-bar"><span class="eyebrow">{'Section' if en else 'Abschnitt'} {prefix}</span>
            {copy_link(section_id, en)}
          </div>
          <h2>{escape(title)}</h2>
          {psalm_card(motifs[section_id], en, catalog)}
          <div class="chapter-body">{blocks}</div>
        </section>""")

    history = "Revision history" if en else "Versionsverlauf"
    if set(motifs) != {target for target, _, _ in toc}:
        raise ValueError("Check the Songs of Ascent mapping")
    toc.append(("verlauf", history, icon("history")))
    entries = []
    for i, n in reversed(list(enumerate(revisions))):
        translated = en and (SOURCES / f"rev{n}.en.md").exists()
        entries.append(revision_row(n, revisions[i-1] if i else None, metadata, en, n == revision, translated))
    sections.append(f'<section class="chapter" id="verlauf"><h2>{history}</h2>{"".join(entries)}</section>')
    title = "Foundations of My Faith" if en else "Bekenntnis des Glaubens"
    display = "Foundations of <em>My Faith</em>" if en else "Bekenntnis <em>des Glaubens</em>"
    intro = ("These convictions shape my faith. They reflect how I understand Scripture today. Earlier versions show how my understanding has changed."
             if en else "Diese Überzeugungen prägen meinen Glauben. Hier halte ich fest, wie ich die Bibel heute verstehe. Frühere Fassungen zeigen, wo sich mein Verständnis verändert hat.")
    credit = ('New King James Version® (NKJV®), © 1982 Thomas Nelson. Verse previews by <a href="https://www.biblegateway.com/versions/New-King-James-Version-NKJV-Bible/">Bible Gateway</a>.'
              if en else 'Schlachter 2000 (SLT), © Genfer Bibelgesellschaft · <a href="https://www.bibleserver.com/bible/SLT">ERF Bibleserver</a>')
    date = date_label(entry.get('date'), en)
    meta = f'Revision {revision}' + (f'<span class="dot"></span>{date}' if date else '')
    content = f"""{hero(display, intro, meta)}
    <div class="wrap layout">
      {sidebar(toc, en, reading_controls(en))}
      <main id="inhalt" tabindex="-1">{chr(10).join(sections)}</main>
    </div>{psalm_reader(en)}"""
    return page(title, content, "reader", en, credit)


def build():
    revisions = sorted(int(p.stem[3:]) for p in SOURCES.glob("rev*.md") if p.stem[3:].isdigit())
    latest = revisions[-1]
    catalog = passages()
    metadata = json.loads((SOURCES / "history.json").read_text("utf-8-sig"))
    sample_label = "1. Johannes 4,8–10"
    url, verses = catalog[sample_label]
    motif = psalm_card(0, False, catalog, example=True)
    pages = {
        GERMAN: reader(latest, False, revisions, catalog, metadata),
        ENGLISH: reader(latest, True, revisions, catalog, metadata),
        "design-system.html": design_page(paragraph("Gott ist Liebe (1. Johannes 4,8–10).", False, catalog),
                                         verse_card(sample_label, escape(url), verses, False), revisions, metadata, motif),
    }
    for name, page in pages.items():
        (ROOT / name).write_text(page, encoding="utf-8")
    for old, new in zip(revisions, revisions[1:]):
        build_diff(old, new, ROOT / f"vergleich-{old}-{new}.html")
    if len(revisions) > 1:
        build_diff(*revisions[-2:], ROOT / "glaubensgrundlagen-diff.html")

    names = list(pages) + [f"vergleich-{a}-{b}.html" for a, b in zip(revisions, revisions[1:])]
    if len(revisions) > 1:
        names.append("glaubensgrundlagen-diff.html")
    versions = {}
    for name in names:
        html = (ROOT / name).read_text("utf-8")
        versions[name] = re.search(r'data-build="([a-f0-9]{12})"', html)[1]
    (ROOT / "versions.json").write_text(json.dumps(versions, indent=2) + "\n", encoding="utf-8")
    de, en = (f"{name}?v={versions[name]}" for name in (GERMAN, ENGLISH))
    index = f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Glaubensgrundlagen</title>
<script>location.replace("{de}" + location.hash)</script>
<noscript><meta http-equiv="refresh" content="0;url={de}"></noscript></head>
<body><a href="{de}">Glaubensgrundlagen lesen</a> · <a lang="en" href="{en}">Read in English</a></body></html>
"""
    (ROOT / "index.html").write_text(index, encoding="utf-8")


if __name__ == "__main__":
    build()
