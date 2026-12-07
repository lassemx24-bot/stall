"""Wandelt einen Satz in deine Handschrift um.

Aufruf:
  python schreiben.py "Dein Satz hier."
  python schreiben.py "Dein Satz hier." --ausgabe ausgabe/meinsatz.png

Ergebnis: ein PNG-Bild im Ordner ausgabe/ (Standard: ausgabe/satz.png).
Einstellungen (Größe, Schwankung, Farbe ...) stehen in einstellungen.yaml.
"""

import argparse
import random
import sys
from pathlib import Path

import yaml

from setzer import setze_zeile, zeichne
from zeichensatz import Zeichensatz, text_vorbereiten

ORDNER = Path(__file__).resolve().parent


def einstellungen_laden():
    with open(ORDNER / "einstellungen.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser(description="Text in Handschrift umwandeln")
    parser.add_argument("text", help="der Satz, der geschrieben werden soll")
    parser.add_argument("--ausgabe", default=str(ORDNER / "ausgabe" / "satz.png"))
    args = parser.parse_args()

    einst = einstellungen_laden()
    zeichensatz = Zeichensatz(ORDNER / "ausschnitte", ORDNER / "aussortiert.txt")
    if not zeichensatz.varianten:
        sys.exit("Keine Ausschnitte gefunden. Bitte zuerst 'python ausschneiden.py' ausführen.")

    text = text_vorbereiten(args.text)
    teile, fehlende = zeichensatz.zerlegen(text)

    if fehlende:
        zeichen = sorted({z for _, z in fehlende})
        print("Für diese Zeichen gibt es noch keine Schriftprobe:")
        for z in zeichen:
            stellen = [str(i + 1) for i, f in fehlende if f == z]
            print(f"  '{z}'  (an Stelle {', '.join(stellen)} im Text)")
        if einst.get("fehlende_zeichen", "abbrechen") != "luecke":
            sys.exit("Nichts erzeugt. Bitte Proben ergänzen oder den Text ändern.")
        print("Diese Stellen bleiben leer.")

    einzeln = zeichensatz.nur_eine_variante(teile)
    if einzeln:
        print("Hinweis: nur eine Variante vorhanden für:", " ".join(einzeln))

    startwert = einst.get("zufall", {}).get("startwert")
    zufall = random.Random(startwert)
    platzierungen, _ = setze_zeile(teile, zeichensatz, einst, zufall)
    bild = zeichne(platzierungen, einst["stift"]["farbe"])
    Path(args.ausgabe).parent.mkdir(parents=True, exist_ok=True)
    bild.save(args.ausgabe)
    print(f"Gespeichert: {args.ausgabe}  ({bild.width} x {bild.height} Pixel)")


if __name__ == "__main__":
    main()
