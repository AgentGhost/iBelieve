"""Live catalogue using the same markup, tokens and behaviours as the reader."""
from build_diff import comparison_key, diff_inline, revision_chooser
from ui import (ENGLISH, GERMAN, ICONS, copy_link, hero, icon, page, revision_row,
                language_menu, sidebar, stepper, switch, verse_switch, wordmark)


def swatches(en):
    roles = {
        "bg": "Papier", "paper": "Fläche", "ink": "Text", "muted": "Sekundärtext",
        "accent": "Akzent", "soft": "Auswahl", "line": "Trennlinie", "gold": "Kapitel",
        "insert": "Ergänzung", "delete": "Entfernung", "focus": "Fokus", "heading": "Überschrift",
        "added-ink": "Ergänzter Text", "removed-ink": "Entfernter Text",
    }
    if en:
        roles = {
            "bg": "Paper", "paper": "Surface", "ink": "Text", "muted": "Secondary text",
            "accent": "Accent", "soft": "Selection", "line": "Divider", "gold": "Chapter",
            "insert": "Addition", "delete": "Deletion", "focus": "Focus", "heading": "Heading",
            "added-ink": "Added text", "removed-ink": "Removed text",
        }
    return "".join(f"""<button class="swatch" data-token="--{key}" title="{'Copy colour value' if en else 'Farbwert kopieren'}">
      <span style="background:var(--{key})"></span><strong>{role}</strong>
      <code>--{key}</code><output></output>{icon("copy")}</button>""" for key, role in roles.items())


def specimen(title, content):
    return f'<div class="specimen"><h3>{title}</h3><div class="sample">{content}</div></div>'


def design_page(example, card, revisions, metadata, motif, sample_toc, en=False):
    def tr(de, english):
        return english if en else de

    home = ENGLISH if en else GERMAN
    title = tr("Design-System", "Design system")
    sections, toc = [], []

    def section(target, label, content):
        toc.append((target, label, str(len(toc) + 1).zfill(2)))
        sections.append(f'<section class="chapter" id="{target}"><h2>{label}</h2>{content}</section>')

    section("farben", tr("Farben", "Colours"), f"""
      <p class="hint">{tr('Wähle eine Farbe, um ihren Hexwert zu kopieren. Wechsle oben zwischen heller und dunkler Farbpalette.', 'Select a colour to copy its hex value. Use the theme button above to switch between light and dark palettes.')}</p>
      <div class="swatches">{swatches(en)}</div>""")
    section("schrift", tr("Typografie", "Typography"), f"""
      <div class="type-spec">
        <div><code>{tr('STIX Two Text · Titel', 'STIX Two Text · Title')}</code><span class="display">{tr('Bekenntnis <em>des Glaubens</em>', 'Foundations of <em>My Faith</em>')}</span></div>
        <div><code>{tr('STIX Two Text · Kapitel', 'STIX Two Text · Chapter')}</code><h2>{tr('Die Heilige Schrift', 'Holy Scripture')}</h2></div>
        <div><code>{tr('STIX Two Text · Lesetext', 'STIX Two Text · Body text')}</code><p class="text">{tr('Diese Überzeugungen prägen meinen Glauben.', 'These convictions shape my faith.')}</p></div>
        <div><code>DM Sans · Navigation</code><a class="action" href="{home}#verlauf">{icon('history')}{tr('Versionsverlauf', 'Revision history')}</a></div>
        <div><code>{tr('DM Sans · Kapitelmarke', 'DM Sans · Chapter label')}</code><span class="eyebrow">{tr('Abschnitt 01', 'Section 01')}</span></div>
      </div>""")
    scale = "".join(f'<div><code>--space-{n}</code><span style="width:var(--space-{n})"></span>{n * 4} px</div>'
                    for n in (1, 2, 3, 4, 6, 8, 12, 16))
    section("masse", tr("Abstände und Formen", "Spacing and shapes"), f"""<div class="scale">{scale}</div>
      <div class="row shape-samples"><span>Radius · 8 px</span><span>Radius · 14 px</span><span>{tr('Schatten der Vorschau', 'Preview shadow')}</span></div>""")

    icons = "".join(f'<div>{icon(key)}<code>{key}</code></div>' for key in ICONS)
    section("marke", tr("Marke und Symbole", "Brand and icons"),
            specimen(tr("Wortmarke und Illustration", "Wordmark and illustration"), f'<div class="row identity">{wordmark()}<img class="branch" src="assets/olive.webp" alt="{tr("Olivenzweig", "Olive branch")}"></div>') +
            f'<div class="glyphs">{icons}</div>')
    section("navigation", "Navigation", specimen(tr("Seitenwechsel", "Page navigation"), f"""
        <nav class="tabs example-tabs" aria-label="{tr('Beispiel für die Seitennavigation', 'Example of page navigation')}">
          <a href="{home}">{icon('book')}{tr('Bekenntnis', 'Confession')}</a>
          <a href="{home}#verlauf">{icon('history')}{tr('Versionen', 'Versions')}</a>
          <a href="#navigation" aria-current="page">{icon('grid')}{tr('Design-System', 'Design system')}</a>
        </nav>""") + specimen(tr("Kapitelnavigation und Psalmfolge", "Chapters and Psalm order"), f"""
        <p class="hint">{tr('Links steht die Kapitelnummer, rechts der zugehörige Stufenpsalm. Schalte die Psalmfolge ein, um die Kapitel nach Psalm 120 bis 134 zu ordnen. Die ersten beiden bleiben an ihrem Platz.', 'The chapter number is on the left and its psalm on the right. Turn on Psalm order to follow Psalms 120–134. The first two chapters stay in place.')}</p>
        {sidebar(sample_toc, en, example=True)}
        <p class="hint">{tr('Die Links öffnen das jeweilige Kapitel im Bekenntnis. Der Schalter verändert nur dieses Beispiel.', 'The links open the corresponding chapters in the confession. The switch only affects this example.')}</p>""") + specimen(tr("Stufenpsalmen · Leitvers", "Songs of Ascent · Key verse"), f"""
        {motif}"""))
    section("aktionen", tr("Bedienelemente", "Controls"), specimen(tr("Links und Schaltflächen", "Links and buttons"), f"""
        <div class="row"><a class="action" href="{home}">{icon("left")}{tr('Zum Bekenntnis', 'Back to the confession')}</a>
          <a class="verse" href="{home}#s1">{tr('Die Heilige Schrift', 'Holy Scripture')}</a>
          {copy_link("aktionen", en)}<button class="tool print" title="{tr('Drucken', 'Print')}" aria-label="{tr('Drucken', 'Print')}">{icon("print")}</button>
        </div>""") + specimen(tr("Sprache und Schriftgröße", "Language and text size"), f"""
        <div class="row">{language_menu(en, design=True)}{stepper(en)}</div>""") +
        specimen(tr("Zustände", "States"), f"""<div class="row states">
          <span><span class="tool">{icon('link')}</span>{tr('Standard', 'Default')}</span>
          <span><span class="tool hover-example">{icon('link')}</span>Hover</span>
          <span><span class="tool focus-example">{icon('link')}</span>{tr('Fokus', 'Focus')}</span>
          <span><button class="tool" aria-label="{tr('Deaktiviert', 'Disabled')}" disabled>{icon('link')}</button>{tr('Deaktiviert', 'Disabled')}</span>
        </div>"""))
    section("verse", tr("Bibelstellen", "Scripture references"), f"""
        <p class="hint">{tr('Schalte „Verse im Text“ ein, um den Vers unter dem Absatz zu lesen. Bei ausgeschaltetem Schalter öffnet sich die Vorschau per Maus, Tastatur oder Antippen.', 'Turn on “Inline verses” to read the passage below the paragraph. Otherwise, hover, focus or tap the reference to see a preview.')}</p>
        <div class="reader-tools" hidden>{verse_switch(en)}</div>
        {example}
        <div class="fixed-example"><h3>{tr('Versblock', 'Scripture block')}</h3><div class="verse-col">{card}</div></div>""")
    latest = revisions[-1]
    previous = revisions[-2] if len(revisions) > 1 else None
    section("versionen", tr("Versionen und Vergleich", "Versions and comparison"),
            revision_row(latest, previous, metadata, en, True, en) +
            specimen(tr("Fassungen auswählen", "Select revisions (German)"), revision_chooser(revisions, latest, en)) +
            specimen(tr("Textvergleich", "Text comparison"), f"""<div class="diff-tools">{comparison_key(en)}
            <div class="filter" hidden>{switch(tr('Nur Änderungen', 'Changes only'), 'changes-only')}</div></div>
            <div class="diff-text"><p class="equal">{tr('Diese Überzeugungen prägen meinen Glauben.', 'These convictions shape my faith.')}</p>
            <p class="text">{diff_inline(tr('Die Heilige Schrift ist Gottes Wort.', 'Scripture is God’s word.'), tr('Die Bibel ist Gottes inspiriertes Wort.', 'The Bible is God’s inspired word.'))}</p></div>"""))
    banner = hero(title, tr("Farben, Schriften und interaktive Bausteine für das Bekenntnis und den Versionsvergleich.", "Colours, typography and interactive components for the confession and revision comparisons."), "iBelieve")
    content = f"""{banner}<div class="wrap layout">
      {sidebar(toc, en)}<main id="inhalt" tabindex="-1">{''.join(sections)}</main>
    </div>"""
    return page(title, content, "design", en, credit=f'<a href="{home}">{tr("Zum Bekenntnis", "Back to the confession")}</a>')
