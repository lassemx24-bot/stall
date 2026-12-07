# Handschrift-Generator

## Zweck
Ein Programm, das Text in die eigene Handschrift des Nutzers umwandelt.
Grundlage sind eingescannte bzw. gezeichnete Schriftproben (Ordner `proben/`).
Daraus werden einzelne Zeichen ausgeschnitten und beim Schreiben zufällig
zusammengesetzt, damit es natürlich aussieht.

- Teil 1 (aktuell): einen einzelnen Satz in Handschrift als PNG ausgeben.
- Teil 2 (später): ganze Texte aus `text.txt`, Zeilen- und Seitenumbruch,
  PNG pro Seite + PDF, Einstellungen in einer Konfigurationsdatei,
  Hintergrund weiß/liniert/kariert, zusätzliche Proben (Buchstabenpaare,
  ganze Wörter) werden bevorzugt verwendet (längstes passendes Stück zuerst).

## Ordnerstruktur
```
handschrift/
  CLAUDE.md          diese Datei
  einstellungen.yaml Einstellungen zum Ändern ohne Programmieren
  aussortiert.txt    Ausschnitte, die nicht benutzt werden sollen (ein Name pro Zeile)
  ausschneiden.py    schneidet Zeichen aus den Proben aus, erstellt ausgabe/uebersicht.png
  schreiben.py       Hauptprogramm: python schreiben.py "Satz"  -> ausgabe/satz.png
  zeichensatz.py     lädt Ausschnitte, Dateinamen, längstes passendes Stück, Variantenwahl
  setzer.py          ordnet Zeichen an (Schwankungen) und zeichnet das Bild
  plaene/            pro Probenblatt: welche Zeichen in welcher Zeile stehen
  proben/            Original-Schriftproben (Kopien, privat, nicht in git)
  ausschnitte/       ausgeschnittene Zeichen, z. B. a_01.png (privat, nicht in git)
  ausgabe/           erzeugte Bilder/PDFs (privat, nicht in git)
```

Ablauf: `python ausschneiden.py` (einmal, bzw. nach neuen Proben), dann
`python schreiben.py "Text"`.

### Wie die Ausschnitte aufgebaut sind
- Alle PNGs sind 220 px hoch, die Grundlinie liegt immer bei Pixelzeile 150
  (`BILD_HOEHE`, `GRUNDLINIE` in zeichensatz.py). Hintergrund durchsichtig,
  nur die Deckkraft zählt; die Stiftfarbe wird beim Schreiben eingesetzt.
- Dateiname = Text des Stücks + Nummer. Großbuchstaben: `A_gross_01.png`
  (Windows unterscheidet a/A nicht). Satzzeichen mit Namen, z. B.
  `fragezeichen_01.png`. Mehrbuchstabige Stücke einfach `und_01.png`, `ch_01.png`.
- Der Zeichensatz nimmt immer das längste passende Stück (schon eingebaut),
  daher werden spätere Paar-/Wortproben automatisch bevorzugt.

### Vorbereitet für Teil 2
- `setze_zeile()` setzt eine Zeile ab beliebiger Position; für Zeilen-/Seitenumbruch
  wird sie pro Zeile aufgerufen (Breite eines Wortes vorher messen).
- `einstellungen.yaml` hat schon den Abschnitt `seite` (noch nicht benutzt).
- PDF: reportlab ist vorhanden.
- Neue Proben: entweder Blatt + Plan in `plaene/`, oder (noch zu bauen)
  einzelne Bilder mit Namen = Inhalt, z. B. `proben/stuecke/und.png`.

Das restliche Repository (`stall`) ist eine Website. Das Handschrift-Projekt
liegt bewusst getrennt im Unterordner `handschrift/`, damit nichts davon auf
der Website landet.

## Regeln
- Nur in diesem Projektordner arbeiten, nichts außerhalb ändern.
- Alles läuft lokal. Schriftproben nirgendwohin schicken, keine Online-Dienste
  oder KI-APIs für die Verarbeitung.
- Vor jeder Installation (z. B. Python-Pakete) den Nutzer fragen und sagen, wofür.
- Originalbilder werden nie verändert, nur Kopien in `proben/` benutzt.
- Fehlende Zeichen werden klar gemeldet, nie geraten oder ersetzt.
- Kleine Schritte; nach jedem größeren Schritt Ergebnis zeigen und Rückmeldung abwarten.
- Erklärungen kurz und ohne Fachjargon (Nutzer ist Anfänger).
- `proben/`, `ausschnitte/`, `ausgabe/` stehen in `.gitignore` (privat).
- Diese Datei bei jeder Änderung am Stand aktuell halten.

## Technik
- Python 3.13, bereits vorhanden: Pillow (Bilder), numpy (Rechnen mit Pixeln),
  reportlab (PDF, für Teil 2), PyYAML (Konfigurationsdatei, für Teil 2).
- Bisher keine Installation nötig.

## Probe 1: `proben/handschrift_01.jpg`
- 2576 × 689 Pixel, digital geschrieben, reiner weißer Hintergrund, schwarze Schrift.
- Großbuchstaben ca. 50–60 px hoch, Kleinbuchstaben (x-Höhe) ca. 20–25 px.
- Enthält: A–Z, a–z (x, y, z klein in Zeile 5), Ziffern 1–9 und 0 (je nur 1×),
  ! ? . , ; : -  „ "  ( )  Ä ä Ö ö Ü ü (je nur 1×).
- Fehlt: ß, Apostroph ', Schrägstrich /, &, €.

## Aktueller Stand
- [x] Schritt 1: Bild geprüft, Kopie in `proben/` abgelegt, CLAUDE.md angelegt.
- [x] Schritt 2: 200 Ausschnitte für 79 Zeichen, Übersicht in ausgabe/uebersicht.png.
      Sonderfälle im Plan: erstes A/N und zweites/drittes f getrennt; drittes M und Ä mit Punkten zusammengefasst.
- [x] Schritt 3: schreiben.py für einen Satz (zufällige Variante, nie zweimal dieselbe
      hintereinander, Schwankung bei Größe/Neigung/Abstand/Höhe, fehlende Zeichen werden gemeldet).
- [x] Schritt 4: Testsatz erzeugt (ausgabe/satz.png).
- [ ] Nutzer sortiert schlechte Ausschnitte aus (aussortiert.txt).
- [ ] Teil 2: ganze Texte, Umbruch, Seiten, PDF, Hintergründe, Wort-/Paarproben.

Bekannte Schwächen: Ziffern und Umlaute nur je 1 Variante; 1_02 (aus "10") sieht
fast wie eine 7 aus; Auflösung der Probe klein (x-Höhe ca. 22 px).
