"""Shared markup for the static reader, comparisons and component catalogue."""
from datetime import date
from html import escape
from hashlib import sha256
from pathlib import Path


def asset_url(name):
    source = (Path(__file__).resolve().parents[1] / name).read_text("utf-8")
    return f"{name}?v={sha256(source.encode()).hexdigest()[:12]}"


GERMAN = "glaubensgrundlagen.html"
ENGLISH = "foundations-of-faith.html"
DESIGN = "design-system.html"
DESIGN_EN = "design-system.en.html"
IMPRINT = "impressum.html"
IMPRINT_EN = "imprint.html"
PRIVACY = "datenschutz.html"
PRIVACY_EN = "privacy.html"
ICONS = {
    "book": "M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14",
    "history": "M3 11a9 9 0 1 1 2 7M3 5v6h6M12 7v5l3 2",
    "grid": "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
    "globe": "M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M2.5 12h19M12 2.5c-5.5 5-5.5 14 0 19 5.5-5 5.5-14 0-19",
    "moon": "M20.8 14.3A9.2 9.2 0 0 1 9.7 3.2a9.1 9.1 0 1 0 11.1 11.1Z",
    "sun": "M16.5 12a4.5 4.5 0 1 1-9 0 4.5 4.5 0 1 1 9 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5",
    "list": "M8 5h13M8 12h13M8 19h13M3 5h.5M3 12h.5M3 19h.5",
    "link": "M10 13.5a4.8 4.8 0 0 0 7.3.4l3-3A5 5 0 0 0 13.2 4l-1.7 1.7M14 10.5a4.8 4.8 0 0 0-7.3-.4l-3 3A5 5 0 0 0 10.8 20l1.7-1.7",
    "check": "M4 12l5 5L20 6",
    "down": "M6 9l6 6 6-6",
    "up": "M12 20V4m-7 7 7-7 7 7",
    "left": "M20 12H4m7-7-7 7 7 7",
    "external": "M14 4h6v6M20 4 10 14M10 5H5q-1 0-1 1v13q0 1 1 1h13q1 0 1-1v-5",
    "minus": "M5 12h14",
    "plus": "M5 12h14M12 5v14",
    "print": "M6 9V3h12v6M6 17H3V9h18v8h-3M6 14h12v7H6zM17 11.5h.5",
    "copy": "M9 9h12v12H9zM15 6V3H3v12h3",
}


def icon(name):
    return (f'<svg class="icon i-{name}" aria-hidden="true" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{ICONS[name]}"/></svg>')


def wordmark():
    return """<span class="brand"><svg aria-hidden="true" viewBox="0 0 44 40" fill="none" stroke="currentColor"
        stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M22 3v19M16 9h12M6 14q10 1 16 11 6-10 16-11v16q-10 0-16 6-6-6-16-6zM22 25v11"/>
        <path d="M2 19v15q11-1 20 3 9-4 20-3V19"/></svg>iBelieve</span>"""


def stepper(en):
    return f"""<div class="stepper">
                <button data-step="-1" aria-label="{'Smaller' if en else 'Kleiner'}">{icon('minus')}</button>
                <button data-step="0" aria-label="{'Reset size' if en else 'Größe zurücksetzen'}"><output>100%</output></button>
                <button data-step="1" aria-label="{'Larger' if en else 'Größer'}">{icon('plus')}</button>
              </div>"""


def language_menu(en, design=False, alt_urls=None):
    de_url, en_url = alt_urls or ((DESIGN, DESIGN_EN) if design else (GERMAN, ENGLISH))
    language = "Language" if en else "Sprache"
    return f"""<details class="menu language">
          <summary class="tool" aria-label="{language}">{icon("globe")}{"EN" if en else "DE"}{icon("down")}</summary>
          <div class="popover"><a href="{de_url}" lang="de" hreflang="de">Deutsch{"" if en else icon("check")}</a>
          <a href="{en_url}" lang="en" hreflang="en">English{icon("check") if en else ""}</a></div>
        </details>"""


def topbar(active, en, alt_urls=None):
    home = ENGLISH if en else GERMAN
    entries = [
        ("reader", home, "book", "Confession" if en else "Bekenntnis"),
        ("history", home + "#verlauf", "history", "Versions" if en else "Versionen"),
        ("design", DESIGN_EN if en else DESIGN, "grid", "Design system" if en else "Design-System"),
    ]
    links = []
    for key, href, glyph, label in entries:
        current = ' aria-current="page"' if key == active else ""
        links.append(f'<a href="{href}" data-page="{key}"{current}>{icon(glyph)}{label}</a>')
    theme = "Dark mode" if en else "Dunkelmodus"
    size = "Text size" if en else "Schriftgröße"
    languages = language_menu(en, active == "design", alt_urls) if (alt_urls or active in ("reader", "design")) else ""
    return f"""<header class="masthead">
      <div class="wrap bar">
        <a class="home" href="{home}">{wordmark()}</a>
        <nav class="tabs" aria-label="{'Main menu' if en else 'Hauptmenü'}">{''.join(links)}</nav>
        <div class="tools">{languages}
          <details class="menu resize" hidden>
            <summary class="tool" aria-label="{size}" title="{size}">Aa</summary>
            <div class="popover"><strong>{size}</strong>
              {stepper(en)}
            </div>
          </details>
          <button class="tool theme" hidden aria-label="{theme}" title="{theme}">{icon('moon')}{icon('sun')}</button>
        </div>
      </div>
      <div class="progress"></div>
    </header>"""


def page(title, content, active, en=False, credit="", alt_urls=None):
    lang = "en" if en else "de"
    imprint_href, imprint_label = (IMPRINT_EN, "Imprint") if en else (IMPRINT, "Impressum")
    privacy_href, privacy_label = (PRIVACY_EN, "Privacy") if en else (PRIVACY, "Datenschutz")
    legal_nav = (f'<nav class="footer-links" aria-label="{"Legal" if en else "Rechtliches"}">'
                 f'<a href="{imprint_href}">{imprint_label}</a>'
                 f'<a href="{privacy_href}">{privacy_label}</a></nav>')
    html = f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>{escape(title)} · iBelieve</title>
  <link rel="stylesheet" href="{asset_url("reader.css")}">
  <script defer src="{asset_url("reader.js")}"></script>
</head>
<body id="top" data-view="{active}">
  <a class="skip" href="#inhalt">{'Skip to content' if en else 'Zum Inhalt'}</a>
  {topbar(active, en, alt_urls)}
  {content}
  <footer class="wrap footer">
    <div class="footer-meta">{credit}{legal_nav}</div>
    <a class="action" href="#top">{'Back to top' if en else 'Nach oben'}{icon("up")}</a>
  </footer>
  <div class="toast" role="status" hidden></div>
</body>
</html>
"""
    version = sha256(html.encode()).hexdigest()[:12]
    return html.replace('<html lang=', f'<html data-build="{version}" lang=', 1)


def hero(title, subtitle, eyebrow):
    return f"""<div class="hero">
      <div class="wrap">
        <div class="hero-copy"><div class="eyebrow">{eyebrow}</div>
          <h1>{title}</h1><p>{subtitle}</p>
        </div>
        <img class="branch" src="assets/olive.webp" alt="" width="1200" height="600">
      </div>
    </div>"""


def sidebar(items, en=False, controls="", *, example=False):
    heading = "Contents" if en else "Inhalt"
    home = (ENGLISH if en else GERMAN) if example else ""
    nav_label = ("Confession chapters" if en else "Kapitelnavigation im Bekenntnis") if example else heading
    rows = []
    for target, label, prefix, *psalm in items:
        suffix = f'<span class="toc-psalm" data-psalm="{psalm[0]}">Ps {psalm[0]}</span>' if psalm else ""
        rows.append(f'<li><a href="{home}#{target}"><span>{prefix}</span>{escape(label)}{suffix}</a></li>')
    if controls:
        controls = f'<div class="reader-tools" hidden>{controls}<button class="tool print" title="{"Print" if en else "Drucken"}" aria-label="{"Print" if en else "Drucken"}">{icon("print")}</button></div>'
    if example:
        controls = f'<div class="reader-tools" hidden>{order_switch(en)}</div>'
    return f"""<nav class="contents{' example-nav' if example else ''}" aria-label="{nav_label}">
      <details open><summary>{icon('list')}{heading}{icon('down')}</summary>
        <ol>{''.join(rows)}</ol>
      </details>
{controls}
    </nav>"""


def switch(label, key):
    return f"""<label class="switch"><input type="checkbox" role="switch" id="{key}">
        <span class="track"></span>{label}</label>"""


def verse_switch(en):
    return switch("Inline verses" if en else "Verse im Text", "inline-verses")


def order_switch(en):
    return switch("Psalm order" if en else "Psalmfolge", "psalm-order")


def reading_controls(en):
    return order_switch(en) + verse_switch(en)


def copy_link(target, en=False):
    label = "Copy section link" if en else "Abschnittslink kopieren"
    return f'<button hidden class="tool" data-link="{target}" title="{label}" aria-label="{label}">{icon("link")}</button>'


def date_label(iso, en):
    if not iso:
        return ""
    value = date.fromisoformat(iso)
    months = ("January February March April May June July August September October November December" if en else
              "Januar Februar März April Mai Juni Juli August September Oktober November Dezember").split()
    month = months[value.month - 1]
    label = f"{month} {value.day}, {value.year}" if en else f"{value.day}. {month} {value.year}"
    return f'<time datetime="{iso}">{label}</time>'


def revision_row(number, previous, metadata, en, current, translated):
    entry = metadata.get(str(number), {})
    title = "Current" if en else "Aktuell"
    badge = f'<span class="badge">{title}</span>' if current else ""
    label = "English text" if translated else ("German original" if en else "Originaltext")
    source = f'docs/revisions/rev{number}{".en" if translated else ""}.md'
    actions = [f'<a class="action" href="{source}">{icon("book")}{label}</a>']
    if previous:
        label = f"Compare with revision {previous} (German)" if en else f"Mit Revision {previous} vergleichen"
        actions.append(f'<a class="action" href="vergleich-{previous}-{number}.html">{icon("history")}{label}</a>')
    return f"""<article class="revision">
      <div class="row"><h3>Revision {number}</h3>{badge}{date_label(entry.get('date'), en)}</div>
      <p>{escape(entry.get("en" if en else "de", ""))}</p>
      <div class="row">{''.join(actions)}</div>
    </article>"""
