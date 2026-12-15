# Glaubensgrundlagen

Eine persönliche Darstellung meines Glaubens. [Deutsch lesen](glaubensgrundlagen.html) · [Read in English](foundations-of-faith.html) · [Letzte Änderungen](glaubensgrundlagen-diff.html) · [Design-System](design-system.html)

## Lesen und veröffentlichen

Lokal öffnet man `index.html`. Die statischen Dateien im Projektstamm eignen sich für GitHub Pages. Als Veröffentlichungsquelle den gewünschten Branch und dessen Stammverzeichnis wählen. Die Adresse der deutschen Hauptseite und der bisherige Vergleichslink bleiben erhalten.

Der Build erzeugt auch `index.html` und `versions.json`. Beide Dateien gehören zu jeder Veröffentlichung. Beim Öffnen über HTTP oder HTTPS prüft die Seite anhand von `versions.json`, ob eine neuere Fassung verfügbar ist. Beim Wechsel bleiben Kapitel und URL-Parameter erhalten. Ohne Netzverbindung bleibt die geladene Fassung lesbar.

Die deutsche Seite enthält die lokalen SLT-Bibeltexte. Die englische Übersetzung verwendet die NKJV über die [Versvorschau von Bible Gateway](https://www.biblegateway.com/share/tooltips/). Dafür ist eine Internetverbindung erforderlich. Jede englische Zitation verlinkt zusätzlich direkt zur NKJV bei Bible Gateway. Die englische Übersetzung gibt den deutschen Text wieder. Für die Entwicklung der Glaubensaussagen ist der deutsche Revisionsverlauf maßgeblich.

Bei eingeschaltetem „Verse im Text“ stehen die Verse unter dem Absatz, auch innerhalb einer Aufzählung. Bei ausgeschaltetem Schalter öffnet sich die Vorschau per Maus, Tastatur oder Antippen. Auf Touchgeräten ist die Absatzansicht voreingestellt. Der Browser merkt sich die Auswahl. Ohne JavaScript erscheint die Absatzansicht.

## Gestaltung und Bedienung

Die [Komponentenübersicht](design-system.html) zeigt die Farbwerte beider Ansichten, die aktuellen Schriftgrößen und Zeilenhöhen, Abstände und interaktive Beispiele. Ein Klick auf eine Farbe kopiert ihren Hexwert. Die Versvorschau lässt sich dort unabhängig von der Leseansicht ausprobieren.

Der Sprachwechsel führt zum entsprechenden Kapitel. Über das Kettensymbol lässt sich der Link zum jeweiligen Abschnitt kopieren. Das Menü „Aa“ passt die Textgröße an. Ein Klick auf die Prozentangabe setzt sie zurück.

Die gemeinsamen Bausteine liegen in `tools/ui.py`, der Katalog in `tools/design_system.py`. Die Schriften STIX Two Text und DM Sans liegen mit ihren Lizenzen in `assets/`.

## Eine neue Fassung erstellen

1. Im Verzeichnis `docs/revisions/` eine neue deutsche Fassung als `revN.md` und ihre Übersetzung als `revN.en.md` ablegen. Alte Fassungen aufbewahren. Jede Datei beginnt mit einer Titelzeile. Abschnittsüberschriften beginnen mit einer Zahl und einem Punkt. Absätze durch Leerzeilen trennen, Listenpunkte mit `- ` einleiten.
2. Bibelstellen in Klammern schreiben, durch Semikolon und Leerzeichen getrennt. Beispiele sind `(Johannes 17,24; 1. Johannes 4,8–10)` und `(John 17:24; 1 John 4:8–10)`. Neue deutsche Stellen im bestehenden JSON-Format als `data/versesN.json` ergänzen. Die vorhandenen Dateien zeigen das Format mit Stellenbezeichnung, URL, Versnummer und Text.
3. Im Projektstamm `python tools/build_site.py` ausführen. Dazu genügt Python ab 3.9. Der Build erstellt beide Leseseiten, das Design-System, einen dauerhaft adressierbaren Vergleich für jedes aufeinanderfolgende Revisionspaar sowie die Vergleichsseite zur jüngsten Änderung.
4. Texte, Quellen, Vergleiche und erzeugte HTML-Dateien gemeinsam einchecken. Vor der ersten öffentlichen Bereitstellung den Geltungsbereich der vorhandenen SLT-Wiedergabegenehmigung mit der Genfer Bibelgesellschaft klären.

Gestaltung und Interaktion liegen in `reader.css` und `reader.js`. Die ursprünglichen Abruf- und Einfügeskripte dokumentieren den Import des SLT-Bestands. Der aktuelle Build liest die Revisionsquellen und kann beliebig oft wiederholt werden.

In `docs/revisions/history.json` können pro Fassung das Datum, eine Kurzbeschreibung und kurze Titel für die Navigation hinterlegt werden. Die Felder `contents_de` und `contents_en` ordnen die Abschnittsnummer dem Kurztitel zu. Fehlt ein Eintrag, erscheint die vollständige Überschrift.
