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
  CLAUDE.md        diese Datei
  proben/          Original-Schriftproben (Kopien, privat, nicht in git)
  ausschnitte/     ausgeschnittene Einzelzeichen, z. B. a_01.png (privat, nicht in git)
  ausgabe/         erzeugte Bilder/PDFs (privat, nicht in git)
```
Weitere Dateien (Programm, Konfiguration) kommen in späteren Schritten dazu
und werden hier eingetragen.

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
- [ ] Schritt 2: Zeichen ausschneiden, freistellen, auf Grundlinie ausrichten, Übersicht.
- [ ] Schritt 3: Programm für einen Satz.
- [ ] Schritt 4: Testsatz erzeugen und zeigen.
