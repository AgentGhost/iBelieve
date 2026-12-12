"""Build both static readers and the revision archive from local sources."""
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urlencode

from build_diff import build as build_diff

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "docs/revisions"
GERMAN = "glaubensgrundlagen.html"
ENGLISH = "foundations-of-faith.html"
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
            refs = [(label, "https://www.biblegateway.com/passage/?" + urlencode(
                {"search": label.replace("–", "-"), "version": "NKJV"}), []) for label in labels]
        else:
            if not re.search(r"\d+,\d+", group):
                return escape(match[0])
            refs = german_refs(group, catalog)
        links = []
        for label, url, verses in refs:
            href = escape(url, quote=True)
            links.append(f'<a class="verse" href="{href}">{escape(label)}</a>')
            version = "NKJV" if english else "SLT"
            lines = "".join(f'<p><span class="vn">{v["n"]}</span>{escape(v["t"])}</p>' for v in verses)
            if english:
                widget = "https://biblia.com/api/plugins/bibleverse?" + urlencode({
                    "theme": "header", "resourceName": "nkjv", "reference": label.replace("–", "-"), "width": "auto"
                })
                lines = f'<iframe loading="lazy" referrerpolicy="no-referrer" title="{escape(label)} (NKJV)" src="{escape(widget, quote=True)}"></iframe>'
            action = "Read on Bible Gateway" if english else "Kontext lesen"
            cards.append(f'<blockquote class="scripture"><p class="passage-ref"><a class="passage" href="{href}">{escape(label)}</a> · {version}</p>{lines}<a href="{href}">{action}</a></blockquote>')
        return "(" + "; ".join(links) + ")"
    pieces = re.split(r"(\([^()]*\))", text)
    prose = "".join(citation(re.fullmatch(r"\((.*)\)", part)) if part.startswith("(") else escape(part) for part in pieces)
    notes = '<div class="verse-col">' + "".join(cards) + "</div>" if cards else ""
    return f'<div class="block"><p class="text">{prose}</p>{notes}</div>'


def reader(revision, english, revisions, catalog):
    suffix = ".en" if english else ""
    source = SOURCES / f"rev{revision}{suffix}.md"
    content = source.read_text("utf-8-sig").split("\n", 1)[1]
    chunks = re.split(r"^(\d+\. [^\n]+)$", content, flags=re.M)
    sections, toc = [], []
    for title, body in zip(chunks[1::2], chunks[2::2]):
        number = title.split(".")[0]
        toc.append(f'<li><a href="#s{number}">{escape(title)}</a></li>')
        blocks = []
        listing = False
        for i, para in enumerate(re.split(r"\n\s*\n", body.strip())):
            # The original German sources predate explicit Markdown list markers.
            legacy = not english and revision == 2 and (number == "7" or (number in {"2","3","4"} and i > 0))
            item = legacy or para.startswith("- ")
            if item != listing:
                blocks.append('<ul class="points">' if item else "</ul>")
                listing = item
            block = paragraph(para.removeprefix("- "), english, catalog)
            blocks.append(f"<li>{block}</li>" if item else block)
        if listing:
            blocks.append("</ul>")
        sections.append(f'<section id="s{number}"><h2>{escape(title)}</h2>{"".join(blocks)}</section>')
    lang = "en" if english else "de"
    title = "Foundations of My Faith" if english else "Glaubensgrundlagen"
    history = "Revision history" if english else "Versionsverlauf"
    toc.append(f'<li><a href="#verlauf">{history}</a></li>')
    intro = ("These convictions shape my faith. This is how I understand Scripture today. Earlier versions show where my understanding has changed."
             if english else "Diese Überzeugungen prägen meinen Glauben. Hier halte ich fest, wie ich die Bibel heute verstehe. In früheren Fassungen lässt sich nachlesen, wo sich mein Verständnis verändert hat.")
    switch = f'<a lang="de" hreflang="de" href="{GERMAN}">Deutsch</a>' if english else f'<a lang="en" hreflang="en" href="{ENGLISH}">English</a>'
    controls = ('<div class="controls" hidden><label><input id="hover-verses" type="checkbox"> Preview Scripture on hover</label><span class="note">Hover over a reference or focus it with the keyboard to preview the NKJV. Switch this off to read passages beneath each paragraph. Verse text is loaded from Biblia.com.</span></div>' if english else
        '<div class="controls" hidden><label><input id="hover-verses" type="checkbox"> Bibeltexte beim Überfahren anzeigen</label><span class="note">Bei aktiviertem Schalter erscheint der Vers an der Bibelstelle, auch beim Navigieren mit der Tab-Taste. Bei ausgeschaltetem Schalter stehen die Verse unter dem jeweiligen Absatz.</span></div>')
    metadata = json.loads((SOURCES / "history.json").read_text("utf-8-sig"))
    items = []
    for i, n in reversed(list(enumerate(revisions))):
        source_lang = ".en" if english and (SOURCES / f"rev{n}.en.md").exists() else ""
        label = "English text" if source_lang else ("German original" if english else "Deutscher Originaltext")
        item = f'Revision {n} · <a href="docs/revisions/rev{n}{source_lang}.md">{label}</a>'
        if i:
            prev = revisions[i-1]
            compare = f"Compare with revision {prev} (German)" if english else f"Mit Revision {prev} vergleichen"
            item += f' · <a href="vergleich-{prev}-{n}.html">{compare}</a>'
        entry = metadata.get(str(n), {})
        if entry.get(lang):
            item += f'<p>{escape(entry[lang])}</p>'
        date = entry.get("date")
        if date:
            item = f'<time datetime="{escape(date)}">{escape(date)}</time> · ' + item
        items.append(f"<li>{item}</li>")
    sections.append(f'<section id="verlauf"><h2>{history}</h2><ul>{"".join(items)}</ul></section>')
    footer = ('Scripture references open the New King James Version® (NKJV®), © 1982 by Thomas Nelson.' if english else
              'Bibeltexte aus der Schlachter 2000 (SLT), © Genfer Bibelgesellschaft. <a href="https://www.bibleserver.com/bible/SLT">Zur Übersetzung auf ERF Bibleserver</a>')
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><link rel="stylesheet" href="reader.css"><script defer src="reader.js"></script></head>
<body><a class="skip-link" href="#inhalt">{'Skip to content' if english else 'Zum Inhalt'}</a>
<header><div class="language">{switch}</div><h1>{title}</h1><p class="subtitle">{intro}</p>{controls}</header>
<nav class="toc" aria-labelledby="toc"><h2 id="toc">{'Contents' if english else 'Inhalt'}</h2><ol>{"".join(toc)}</ol></nav>
<main id="inhalt" tabindex="-1">{chr(10).join(sections)}</main><footer>{footer}</footer></body></html>
"""


def build():
    revisions = sorted(int(p.stem[3:]) for p in SOURCES.glob("rev*.md") if p.stem[3:].isdigit())
    latest = revisions[-1]
    catalog = passages()
    pages = {name: reader(latest, en, revisions, catalog) for name, en in [(GERMAN, False), (ENGLISH, True)]}
    for name, page in pages.items():
        (ROOT / name).write_text(page, encoding="utf-8")
    for old, new in zip(revisions, revisions[1:]):
        build_diff(old, new, ROOT / f"vergleich-{old}-{new}.html")
    if len(revisions) > 1:
        build_diff(*revisions[-2:], ROOT / "glaubensgrundlagen-diff.html")


if __name__ == "__main__":
    build()
