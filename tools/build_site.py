"""Build both static readers and the revision archive from local sources."""
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urlencode

from build_diff import build as build_diff, dynamic_comparison
from legal import imprint_page, privacy_page
from ui import (DESIGN, DESIGN_EN, ENGLISH, GERMAN, IMPRINT, IMPRINT_EN, PRIVACY, PRIVACY_EN,
                copy_link, date_label, hero, icon, page, revision_row, sidebar, reading_controls)
from design_system import design_page

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "docs/revisions"
REFERENCE = re.compile(r"(?:[1-3] )?([A-Z][a-z]+|Song of Solomon|Song of Songs) \d+:\d+(?:[–,]\d+)*")
ENGLISH_BOOKS = set("""
Genesis Exodus Leviticus Numbers Deuteronomy Joshua Judges Ruth Samuel Kings Chronicles
Ezra Nehemiah Esther Job Psalm Psalms Proverbs Ecclesiastes Isaiah Jeremiah Lamentations
Ezekiel Daniel Hosea Joel Amos Obadiah Jonah Micah Nahum Habakkuk Zephaniah Haggai
Zechariah Malachi Matthew Mark Luke John Acts Romans Corinthians Galatians Ephesians
Philippians Colossians Thessalonians Timothy Titus Philemon Hebrews James Peter Jude Revelation
""".split()) | {"Song of Solomon", "Song of Songs"}
COLON_REF = re.compile(r"(?:^|;\s*)((?:[1-3]\.? )?[^\d;:]+?)\s+\d+\s*:\s*\d+")


def passages():
    labels = json.loads((ROOT / "data/references.json").read_text("utf-8-sig"))
    result = set()
    for label in labels:
        ranges = label.rsplit(" ", 1)[-1].split(",")[-1]
        for part in ranges.split("."):
            bounds = [int(n) for n in part.split("–")]
            if len(bounds) > 2 or not 1 <= bounds[0] <= bounds[-1] <= 176:
                raise ValueError(f"Ungültiger Versbereich: {label}")
        result.add(label)
    return result


def biblegateway_url(label, english):
    if english:
        search = label.replace("–", "-")
        version = "NKJV"
    elif "," in label:
        chapter, ranges = label.split(",", 1)
        search = f"{chapter}:{ranges.replace('.', ',').replace('–', '-')}"
        version = "SCH2000"
    else:
        search = label.replace("–", "-")
        version = "SCH2000"
    return "https://www.biblegateway.com/passage/?" + urlencode({"search": search, "version": version})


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
                raise ValueError(f"Bibelstelle fehlt in der Stellenliste: {label}")
            refs.append((label, biblegateway_url(label, False)))
        book = re.sub(r" \d+,.*$", "", label)
    return refs


def verse_preview(label, english=True):
    # Request individual verse previews so long and non-contiguous ranges stay complete.
    if english:
        chapter, ranges = label.split(":")
        parts = ranges.split(",")
    elif "," in label:
        chapter, ranges = label.split(",", 1)
        parts = ranges.split(".")
    else:
        # Single-chapter books (e.g. "Judas 3") require chapter 1 for Bible Gateway lookups.
        book, ranges = label.rsplit(" ", 1)
        chapter = f"{book} 1"
        parts = ranges.split(".")
    numbers = []
    for part in parts:
        bounds = [int(n) for n in part.split("–")]
        if len(bounds) > 2 or not 1 <= bounds[0] <= bounds[-1] <= 176:
            raise ValueError(f"Invalid verse range: {label}")
        numbers.extend(range(bounds[0], bounds[-1] + 1))
    verses = " ".join(map(str, numbers))
    return f'<div class="preview" data-chapter="{escape(chapter)}" data-verses="{verses}"></div>'


def verse_card(label, href, english):
    version = "NKJV" if english else "SLT"
    lines = verse_preview(label, english)
    return f"""<blockquote class="scripture">
      <div class="passage-ref">{icon("book")}<a class="passage" href="{href}">{escape(label)}</a>
      <span class="badge">{version}</span>
      <a class="context" href="{href}">Bible Gateway{icon("external")}</a></div>
      {lines}
    </blockquote>"""


def paragraph(text, english, catalog, *, cards_only=False):
    cards = []
    def citation(match):
        group = match[1]
        # A time such as "At 12:30" even matches the English reference syntax.
        if english:
            if not any(re.sub(r"^[1-3] ", "", book) in ENGLISH_BOOKS
                       for book in COLON_REF.findall(group)):
                return escape(match[0])
            labels = group.split("; ")
            if not all((m := REFERENCE.fullmatch(label)) and m[1] in ENGLISH_BOOKS for label in labels):
                raise ValueError(f"Unrecognized reference: {group}")
            refs = [(label.replace(",", ", "), biblegateway_url(label, True)) for label in labels]
        else:
            if not (group in catalog or re.search(r"\d+\s*,\s*\d+|\bJudas \d+", group)
                    or any(label.startswith(book + " ") for book in COLON_REF.findall(group)
                           for label in catalog)):
                return escape(match[0])
            refs = german_refs(group, catalog)
        links = []
        for label, url in refs:
            href = escape(url, quote=True)
            links.append(f'<a class="verse" href="{href}">{escape(label)}</a>')
            cards.append(verse_card(label, href, english))
        return "(" + "; ".join(links) + ")"
    pieces = re.split(r"(\([^()]*\))", text)
    prose = "".join(citation(re.fullmatch(r"\((.*)\)", part)) if part.startswith("(") else escape(part) for part in pieces)
    if cards_only:
        return "".join(cards)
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
        text = verse_preview(f"Psalm {psalm}:{verse}", True)
    else:
        url = f"https://www.biblegateway.com/passage/?search=Psalm+{psalm}&amp;version=SCH2000"
        text = verse_preview(f"Psalm {psalm},{verse}", False)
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


def chapter_data(revision, en, revisions, metadata):
    source = SOURCES / f'rev{revision}{".en" if en else ""}.md'
    content = source.read_text("utf-8-sig").split("\n", 1)[1]
    chunks = re.split(r"^(\d+)\. ([^\n]+)$", content, flags=re.M)
    toc = []
    entry = metadata.get(str(revision), {})
    motifs = {row[0]: i for i, row in enumerate(ASCENTS)}
    short_titles = entry.get("contents_en" if en else "contents_de", {})
    numbers = chunks[1::3]
    if numbers != [str(i + 1) for i in range(len(motifs))]:
        raise ValueError(f"{source.name}: Kapitelnummern müssen eindeutig und fortlaufend sein: {numbers}")
    # Each explicit mapping replaces the preceding one. An empty map resets it.
    mapping = {}
    for n in sorted(revisions):
        if n <= revision:
            mapping = metadata.get(str(n), {}).get("section_ids", mapping)
    targets = [mapping.get(number, f"s{number}") for number in numbers]
    if set(mapping).difference(numbers) or set(targets) != set(motifs):
        raise ValueError(f"{source.name}: Ungültige oder doppelte Kapitel-IDs: {targets}")
    for number, title, section_id in zip(numbers, chunks[2::3], targets):
        # Keep published chapter links intact when sections change position.
        prefix = number.zfill(2)
        toc.append((section_id, short_titles.get(number, title), prefix, 120 + motifs[section_id]))
    return toc, list(zip(numbers, chunks[2::3], chunks[3::3]))


def reader(revision, en, revisions, catalog, metadata):
    toc, chapters = chapter_data(revision, en, revisions, metadata)
    entry = metadata.get(str(revision), {})
    sections = []
    for (section_id, _, prefix, psalm), (number, title, body) in zip(toc, chapters):
        blocks = section_body(body, revision, number, en, catalog)
        sections.append(f"""<section class="chapter" id="{section_id}">
          <div class="chapter-bar"><span class="eyebrow">{'Section' if en else 'Abschnitt'} {prefix}</span>
            {copy_link(section_id, en)}
          </div>
          <h2>{escape(title)}</h2>
          {psalm_card(psalm - 120, en, catalog)}
          <div class="chapter-body">{blocks}</div>
        </section>""")

    history = "Revision history" if en else "Versionsverlauf"
    toc.append(("verlauf", history, icon("history")))
    entries = []
    if len(revisions) > 1:
        label = "Compare any two revisions (German)" if en else "Zwei Revisionen vergleichen"
        entries.append(f'<a class="action" href="vergleich.html">{icon("history")}{label}</a>')
    for i, n in reversed(list(enumerate(revisions))):
        translated = en and (SOURCES / f"rev{n}.en.md").exists()
        entries.append(revision_row(n, revisions[i-1] if i else None, metadata, en, n == revision, translated))
    sections.append(f'<section class="chapter" id="verlauf"><h2>{history}</h2>{"".join(entries)}</section>')
    title = "Foundations of My Faith" if en else "Bekenntnis des Glaubens"
    display = "Foundations of <em>My Faith</em>" if en else "Bekenntnis <em>des Glaubens</em>"
    intro = ("These convictions shape my faith. They reflect how I understand Scripture today. Earlier versions show how my understanding has changed."
             if en else "Diese Überzeugungen prägen meinen Glauben. Hier halte ich fest, wie ich die Bibel heute verstehe. Frühere Fassungen zeigen, wo sich mein Verständnis verändert hat.")
    intro += (" Read systematically to see how these beliefs fit together, or follow Psalms 120–134 on a pilgrimage from distress to worship."
              if en else " Die systematische Reihenfolge zeigt, wie die Glaubensaussagen zusammenhängen. In der Psalmfolge führen die Stufenpsalmen 120–134 von der Bedrängnis zur Anbetung.")
    credit = ('New King James Version® (NKJV®), © 1982 Thomas Nelson. Verse previews by <a href="https://www.biblegateway.com/versions/New-King-James-Version-NKJV-Bible/">Bible Gateway</a>.'
              if en else 'Schlachter 2000 (SLT), © 2000 Genfer Bibelgesellschaft. Versvorschau von <a href="https://www.biblegateway.com/versions/Schlachter-2000-SCH2000/">Bible Gateway</a>.')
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
    pages = {}
    for en, home, design in [(False, GERMAN, DESIGN), (True, ENGLISH, DESIGN_EN)]:
        pages[home] = reader(latest, en, revisions, catalog, metadata)
        sample_toc, _ = chapter_data(latest, en, revisions, metadata)
        text = "God is love (1 John 4:8–10)." if en else "Gott ist Liebe (1. Johannes 4,8–10)."
        example = paragraph(text, en, catalog)
        card = paragraph(text, en, catalog, cards_only=True)
        pages[design] = design_page(example, card, revisions, metadata,
                                    psalm_card(0, en, catalog, example=True), sample_toc, en)
    pages[IMPRINT] = imprint_page(False)
    pages[IMPRINT_EN] = imprint_page(True)
    pages[PRIVACY] = privacy_page(False)
    pages[PRIVACY_EN] = privacy_page(True)
    if len(revisions) > 1:
        pages["vergleich.html"] = dynamic_comparison(revisions)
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
<script>
const target = new URL("{GERMAN}", location.href);
target.search = location.search;
target.searchParams.set("v", "{versions[GERMAN]}");
target.hash = location.hash;
location.replace(target.href);
</script>
<noscript><meta http-equiv="refresh" content="0;url={de}"></noscript></head>
<body><a href="{de}">Glaubensgrundlagen lesen</a> · <a lang="en" href="{en}">Read in English</a></body></html>
"""
    (ROOT / "index.html").write_text(index, encoding="utf-8")


if __name__ == "__main__":
    build()
