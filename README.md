# Glaubensgrundlagen

Barrierefreies HTML-Dokument mit 8 Abschnitten zur Versöhnung, Heil, Gericht und
Vollendung – mit eingebetteten Bibeltexten (Schlachter 2000 / SLT) und
Versionsverlauf.

## Dateien

| Datei | Inhalt |
|---|---|
| `glaubensgrundlagen.html` | Hauptseite: Text links, Bibeltexte rechts pro Block, Hover-Toggle, Versionsverlauf |
| `glaubensgrundlagen-diff.html` | Wort-für-Wort-Vergleich Revision 1 → Revision 2 (grün/rot, mit Legende) |
| `docs/revisions/rev1.md`, `rev2.md` | Quelltext jeder Fassung (Plain text, die Revision ist die Quelle der Wahrheit) |
| `tools/` | Pipeline für künftige Revisionen (siehe unten) |

## Barrierefreiheit

- Sprungmarke, semantische Überschriftenstruktur, `aria-label` je Bibeltextblock
- WCAG-AA/AAA-Kontraste (hell/dunkel, `prefers-contrast: more`)
- 18 px Grundschrift, Zoom bis 400 % ohne horizontales Scrollen, Silbentrennung
- Hover-Popup: schaltet ab, ob eine Bibelstelle im Text beim Überfahren
  (Desktop, oder per Tab-Fokus) ihren Bibeltext als Pop-up rendert; Choice
  wird in `localStorage` gespeichert. Die rechte Spalte bleibt immer sichtbar,
  Touch-Geräte nutzen sie direkt.
- Druckansicht: Bibeltexte unter dem jeweiligen Text, Links als Fußnote
- `prefers-reduced-motion` respektiert

## Neue Revision veröffentlichen (Pipeline)

1. **Quelldatei ablegen:** neuen Text als `docs/revisions/revN.md` speichern
   (Absätze durch Leerzeile trennen, Titelzeile `# Revision N …`).
2. **Neue Verse holen:** fehlende Passagen in `tools/fetch_new_verses.py`
   eintragen (URL → Label → Versnummern), ausführen → `versesN.json`.
3. **Hauptseite neu aufbauen:** `glaubensgrundlagen.html` auf den reinen
   Text-HTML-Zustand zurücksetzen (Zitationen als `<a class="verse">`, ohne
   `.block`-Wrapper), dann `tools/insert_verses.py` ausführen – es wickelt jedes
   zitierende Element in `.block` (Text links / Verse rechts) ein und fügt die
   `<blockquote class="scripture">`-Blöcke ein. *(Nicht zweimal hintereinander
   ausführen – es würde doppelt einfügen.)*
4. **Diff-Seite neu erzeugen:** `tools/build_diff.py` (Vergleich der beiden
   letzten `rev*.md`; Revisionsstand im `verlauf`-Abschnitt der Hauptseite und
   im Diff-Titel aktualisieren).
5. **Prüfen:** Tag-Bilanz (`<blockquote>`, `<div class="block">`, `<p>`,
   `<li>` … open = close), Verse gegen bibleserver.com stichprobenartig
   gegenlesen, im Browser und im Druck layout prüfen.

## Quellenhinweis

Bibeltexte: ERF Bibleserver, Schlachter 2000 (SLT) – © Genfer Bibelgesellschaft.
Einbindung mit freundlicher Genehmigung; für eine Weiterveröffentlichung im Web
die Rechtelage mit der Genfer Bibelgesellschaft klären.
