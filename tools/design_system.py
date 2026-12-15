"""Live catalogue using the same markup, tokens and behaviours as the reader."""
from build_diff import comparison_key, diff_inline, revision_chooser
from ui import (GERMAN, ICONS, copy_link, hero, icon, page, revision_row,
                language_menu, sidebar, stepper, switch, verse_switch, wordmark)


def swatches():
    roles = {
        "bg": "Papier", "paper": "Fläche", "ink": "Text", "muted": "Sekundärtext",
        "accent": "Akzent", "soft": "Auswahl", "line": "Trennlinie", "gold": "Kapitel",
        "insert": "Ergänzung", "delete": "Entfernung", "focus": "Fokus", "heading": "Überschrift",
        "added-ink": "Ergänzter Text", "removed-ink": "Entfernter Text",
    }
    return "".join(f"""<button class="swatch" data-token="--{key}" title="Farbwert kopieren">
      <span style="background:var(--{key})"></span><strong>{role}</strong>
      <code>--{key}</code><output></output>{icon("copy")}</button>""" for key, role in roles.items())


def specimen(title, content):
    return f'<div class="specimen"><h3>{title}</h3><div class="sample">{content}</div></div>'


def design_page(example, card, revisions, metadata, motif):
    sections, toc = [], []

    def section(target, label, content):
        toc.append((target, label, str(len(toc) + 1).zfill(2)))
        sections.append(f'<section class="chapter" id="{target}"><h2>{label}</h2>{content}</section>')

    section("farben", "Farben", f"""
      <p class="hint">Wähle eine Farbe, um ihren Hexwert zu kopieren. Wechsle oben zwischen heller und dunkler Farbpalette.</p>
      <div class="swatches">{swatches()}</div>""")
    section("schrift", "Typografie", f"""
      <div class="type-spec">
        <div><code>STIX Two Text · Titel</code><span class="display">Bekenntnis <em>des Glaubens</em></span></div>
        <div><code>STIX Two Text · Kapitel</code><h2>Die Heilige Schrift</h2></div>
        <div><code>STIX Two Text · Lesetext</code><p class="text">Diese Überzeugungen prägen meinen Glauben.</p></div>
        <div><code>DM Sans · Navigation</code><a class="action" href="{GERMAN}#verlauf">{icon('history')}Versionsverlauf</a></div>
        <div><code>DM Sans · Kapitelmarke</code><span class="eyebrow">Abschnitt 01</span></div>
      </div>""")
    scale = "".join(f'<div><code>--space-{n}</code><span style="width:var(--space-{n})"></span>{n * 4} px</div>'
                    for n in (1, 2, 3, 4, 6, 8, 12, 16))
    section("masse", "Abstände und Formen", f"""<div class="scale">{scale}</div>
      <div class="row shape-samples"><span>Radius · 8 px</span><span>Radius · 14 px</span><span>Schatten der Vorschau</span></div>""")

    icons = "".join(f'<div>{icon(key)}<code>{key}</code></div>' for key in ICONS)
    section("marke", "Marke und Symbole",
            specimen("Wortmarke und Illustration", f'<div class="row identity">{wordmark()}<img class="branch" src="assets/olive.webp" alt="Olivenzweig"></div>') +
            f'<div class="glyphs">{icons}</div>')
    section("navigation", "Navigation", specimen("Seitenwechsel", f"""
        <nav class="tabs example-tabs" aria-label="Beispiel für die Seitennavigation">
          <a href="{GERMAN}">{icon('book')}Bekenntnis</a>
          <a href="{GERMAN}#verlauf">{icon('history')}Versionen</a>
          <a href="#navigation" aria-current="page">{icon('grid')}Design-System</a>
        </nav>""") + specimen("Abschnittswechsel", """
        <nav class="contents example-nav" aria-label="Beispiel für die Kapitelnavigation"><ol>
          <li><a href="#navigation" aria-current="location"><span>01</span>Navigation</a></li>
          <li><a href="#aktionen"><span>02</span>Bedienelemente</a></li>
        </ol></nav>""") + specimen("Stufenpsalmen · aktives Lesemotiv", f"""
        <nav class="contents example-nav" aria-label="Beispiel für die Stufenpsalmen">{motif}</nav>"""))
    section("aktionen", "Bedienelemente", specimen("Links und Schaltflächen", f"""
        <div class="row"><a class="action" href="{GERMAN}">{icon("left")}Zum Bekenntnis</a>
          <a class="verse" href="{GERMAN}#s1">Die Heilige Schrift</a>
          {copy_link("aktionen")}<button class="tool print" title="Drucken" aria-label="Drucken">{icon("print")}</button>
        </div>""") + specimen("Sprache und Schriftgröße", f"""
        <div class="row">{language_menu(False)}{stepper(False)}</div>""") +
        specimen("Zustände", f"""<div class="row states">
          <span><span class="tool">{icon('link')}</span>Standard</span>
          <span><span class="tool hover-example">{icon('link')}</span>Hover</span>
          <span><span class="tool focus-example">{icon('link')}</span>Fokus</span>
          <span><button class="tool" aria-label="Deaktiviert" disabled>{icon('link')}</button>Deaktiviert</span>
        </div>"""))
    section("verse", "Bibelstellen", f"""
        <p class="hint">Fahre mit der Maus über die Bibelstelle oder fokussiere sie mit der Tab-Taste. Mit Escape schließt du die Vorschau.</p>
        <div class="reader-tools" hidden>{verse_switch(False)}</div>
        {example}
        <div class="fixed-example"><h3>Versblock</h3><div class="verse-col">{card}</div></div>""")
    latest = revisions[-1]
    previous = revisions[-2] if len(revisions) > 1 else None
    section("versionen", "Versionen und Vergleich",
            revision_row(latest, previous, metadata, False, True, False) +
            specimen("Fassungen auswählen", revision_chooser(revisions, latest)) +
            specimen("Textvergleich", f"""<div class="diff-tools">{comparison_key()}
            <div class="filter" hidden>{switch('Nur Änderungen', 'changes-only')}</div></div>
            <div class="diff-text"><p class="equal">Diese Überzeugungen prägen meinen Glauben.</p>
            <p class="text">{diff_inline('Die Heilige Schrift ist Gottes Wort.', 'Die Bibel ist Gottes inspiriertes Wort.')}</p></div>"""))
    banner = hero("Design-System", "Farben, Schriften und interaktive Bausteine für das Bekenntnis und den Versionsvergleich.", "iBelieve")
    content = f"""{banner}<div class="wrap layout">
      {sidebar(toc)}<main id="inhalt" tabindex="-1">{''.join(sections)}</main>
    </div>"""
    return page("Design-System", content, "design", credit=f'<a href="{GERMAN}">Zum Bekenntnis</a>')
