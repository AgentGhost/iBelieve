# Glaubensgrundlagen

Eine persönliche Darstellung meines Glaubens. [Deutsch lesen](glaubensgrundlagen.html) · [Read in English](foundations-of-faith.html) · [Letzte Änderungen](glaubensgrundlagen-diff.html) · [Design-System](design-system.html)

## Lesen und veröffentlichen

Lokal öffnet man `index.html`. Die statischen Dateien im Projektstamm eignen sich für GitHub Pages. Als Veröffentlichungsquelle den gewünschten Branch und dessen Stammverzeichnis wählen. Die Adresse der deutschen Hauptseite und der bisherige Vergleichslink bleiben erhalten.

Im Versionsverlauf öffnet „Zwei Revisionen vergleichen“ den [freien Vergleich](vergleich.html?von=4&bis=7). Der Browser vergleicht die beiden deutschen Markdown-Dateien direkt. Dafür müssen JavaScript aktiviert und die Seite über HTTP oder HTTPS sowie die Quellen unter `docs/revisions/` erreichbar sein. Die statischen Vergleiche benachbarter Revisionen funktionieren weiterhin beim lokalen Öffnen.

Der Build erzeugt auch `index.html` und `versions.json`. Beide Dateien gehören zu jeder Veröffentlichung. Beim Öffnen über HTTP oder HTTPS prüft die Seite anhand von `versions.json`, ob eine neuere Fassung verfügbar ist. Beim Wechsel bleiben Kapitel und URL-Parameter erhalten. Ohne Netzverbindung bleibt die geladene Fassung lesbar.

Beide Ausgaben laden ihre Bibeltexte live über die [Versvorschau von Bible Gateway](https://www.biblegateway.com/share/tooltips/) – Deutsch als Schlachter 2000 (`SCH2000`), Englisch als NKJV. Dafür ist eine Internetverbindung erforderlich. Jede Zitation verlinkt zusätzlich direkt zur jeweiligen Übersetzung bei Bible Gateway. Die erzeugten HTML-Seiten enthalten keine eingebetteten Verstexte. Die englische Übersetzung gibt den deutschen Text wieder. Für die Entwicklung der Glaubensaussagen ist der deutsche Revisionsverlauf maßgeblich.

Bei eingeschaltetem „Verse im Text“ stehen die Verse unter dem Absatz, auch innerhalb einer Aufzählung. Bei ausgeschaltetem Schalter öffnet sich die Vorschau per Maus, Tastatur oder Antippen. Auf Touchgeräten ist die Absatzansicht voreingestellt. Der Browser merkt sich die Auswahl. Ohne JavaScript erscheint die Absatzansicht.

Beim Drucken bleiben die verlinkten Bibelstellen im Text erhalten. Online geladene Versvorschauen entfallen im Ausdruck, damit der Umfang unabhängig vom Scrollen bleibt.

## Gestaltung und Bedienung

Die [Komponentenübersicht](design-system.html) zeigt die Farbwerte beider Ansichten, die aktuellen Schriftgrößen und Zeilenhöhen, Abstände und interaktive Beispiele. Ein Klick auf eine Farbe kopiert ihren Hexwert. Die Versvorschau lässt sich dort unabhängig von der Leseansicht ausprobieren.

Der Sprachwechsel führt zum entsprechenden Kapitel. Über das Kettensymbol lässt sich der Link zum jeweiligen Abschnitt kopieren. Das Menü „Aa“ passt die Textgröße an. Ein Klick auf die Prozentangabe setzt sie zurück.

Die gemeinsamen Bausteine liegen in `tools/ui.py`, der Katalog in `tools/design_system.py`. Die Schriften STIX Two Text und DM Sans liegen mit ihren Lizenzen in `assets/`.

## Kapitel-Links und Tests

Für jede neue Revision in `docs/revisions/history.json` Datum, Kurztexte und Inhaltsverzeichnisse ergänzen. Die 15 Kapitel müssen in beiden Sprachen fortlaufend von 1 bis 15 nummeriert sein. Ohne eigenes Feld `section_ids` gilt die letzte ausdrücklich gesetzte Zuordnung weiter. Bei einer Umstellung der Kapitel die gesamte Zuordnung der abweichenden Nummern angeben, damit jeder bisherige Link beim gleichen Thema bleibt. Ein leeres Objekt setzt alle IDs auf die jeweilige Kapitelnummer zurück.

Nach dem Build lokal mit Python und Node.js prüfen. GitHub Actions führt dieselben Prüfungen bei Pushes und Pull Requests aus.

~~~sh
node --check reader.js
python -m unittest discover -s tests -v
~~~

## Eine neue Fassung erstellen

1. Im Verzeichnis `docs/revisions/` eine neue deutsche Fassung als `revN.md` und ihre Übersetzung als `revN.en.md` ablegen. Alte Fassungen aufbewahren. Jede Datei beginnt mit einer Titelzeile. Abschnittsüberschriften beginnen mit einer Zahl und einem Punkt. Absätze durch Leerzeilen trennen, Listenpunkte mit `- ` einleiten.
2. Bibelstellen in Klammern schreiben, durch Semikolon und Leerzeichen getrennt. Beispiele sind `(Johannes 17,24; 1. Johannes 4,8–10)` und `(John 17:24; 1 John 4:8–10)`. Neue deutsche Stellen in `data/references.json` ergänzen. Die Datei enthält nur die zulässigen Stellenangaben ohne Bibeltexte.
3. Im Projektstamm `python tools/build_site.py` ausführen. Dazu genügt Python ab 3.9. Der Build erstellt beide Leseseiten, das Design-System, einen dauerhaft adressierbaren Vergleich für jedes aufeinanderfolgende Revisionspaar sowie die Vergleichsseite zur jüngsten Änderung.
4. Texte, Quellen, Vergleiche und erzeugte HTML-Dateien gemeinsam einchecken. Weder die erzeugten Seiten noch `data/` enthalten eingebettete Bibeltexte.

Gestaltung und Interaktion liegen in `reader.css` und `reader.js`. Der aktuelle Build liest die Revisionsquellen und kann beliebig oft wiederholt werden.

In `docs/revisions/history.json` können pro Fassung das Datum, eine Kurzbeschreibung und kurze Titel für die Navigation hinterlegt werden. Die Felder `contents_de` und `contents_en` ordnen die Abschnittsnummer dem Kurztitel zu. Fehlt ein Eintrag, erscheint die vollständige Überschrift.
