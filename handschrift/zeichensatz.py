"""Der Zeichensatz: alle ausgeschnittenen Schriftstücke und ihre Varianten.

Ein "Stück" ist ein Bild mit Text darauf: meist ein einzelner Buchstabe,
später auch Buchstabenpaare ("ch") oder ganze Wörter ("und").
Beim Schreiben wird immer das längste passende Stück zuerst genommen.

Dateinamen: <name>_<nummer>.png, z. B. a_01.png, A_gross_02.png,
fragezeichen_01.png, und_01.png. Großbuchstaben bekommen "_gross", weil
Windows a_01.png und A_01.png nicht unterscheiden kann.
"""

import random
import re
from pathlib import Path

from PIL import Image

# Alle Ausschnitte haben dieselbe Höhe, die Grundlinie liegt immer in derselben Pixelzeile.
BILD_HOEHE = 220
GRUNDLINIE = 150

SONDERNAMEN = {
    "!": "ausrufezeichen", "?": "fragezeichen", ".": "punkt", ",": "komma",
    ";": "semikolon", ":": "doppelpunkt", "-": "bindestrich",
    "„": "anfuehrung_unten", "“": "anfuehrung_oben",
    "(": "klammer_auf", ")": "klammer_zu", "ß": "sz", "'": "apostroph",
    "/": "schraegstrich", "&": "und_zeichen", "€": "euro",
}
_NAME_ZU_TEXT = {v: k for k, v in SONDERNAMEN.items()}


def dateiname(text, nummer):
    """Text eines Stücks -> Dateiname, z. B. ('A', 2) -> 'A_gross_02.png'."""
    if text in SONDERNAMEN:
        name = SONDERNAMEN[text]
    elif len(text) == 1 and text.isupper():
        name = text + "_gross"
    else:
        name = text
    return f"{name}_{nummer:02d}.png"


def text_aus_dateiname(stamm):
    """Umkehrung von dateiname(): 'A_gross_02' -> 'A'. Ohne Nummer geht auch: 'und' -> 'und'."""
    name = re.sub(r"_\d+$", "", stamm)
    if name in _NAME_ZU_TEXT:
        return _NAME_ZU_TEXT[name]
    if name.endswith("_gross") and len(name) == 7:
        return name[0].upper()
    return name


def text_vorbereiten(text):
    """Gerade Anführungszeichen " werden zu „ (öffnend) bzw. “ (schließend),
    weil man „ und “ auf der Tastatur schlecht tippen kann. Sonst bleibt alles gleich."""
    ergebnis, offen = [], False
    for zeichen in text:
        if zeichen in '"”':
            ergebnis.append("“" if offen else "„")
            offen = not offen
        elif zeichen == "„":
            ergebnis.append(zeichen)
            offen = True
        elif zeichen == "“":
            ergebnis.append(zeichen)
            offen = False
        else:
            ergebnis.append(zeichen)
    return "".join(ergebnis)


class Stueck:
    """Ein ausgeschnittenes Bild mit dem Text, den es zeigt."""

    def __init__(self, text, bild, datei):
        self.text = text
        self.bild = bild          # RGBA, Höhe BILD_HOEHE, Grundlinie bei GRUNDLINIE
        self.datei = datei


class Zeichensatz:
    def __init__(self, ordner, aussortiert_datei=None):
        self.ordner = Path(ordner)
        self.varianten = {}       # Text -> Liste von Stücken
        self.zuletzt = {}         # Text -> zuletzt benutztes Stück
        aussortiert = set()
        if aussortiert_datei and Path(aussortiert_datei).exists():
            for zeile in Path(aussortiert_datei).read_text(encoding="utf-8").splitlines():
                zeile = zeile.split("#")[0].strip()
                if zeile:
                    aussortiert.add(Path(zeile).stem)
        for datei in sorted(self.ordner.glob("*.png")):
            if datei.stem in aussortiert:
                continue
            text = text_aus_dateiname(datei.stem)
            bild = Image.open(datei).convert("RGBA")
            self.varianten.setdefault(text, []).append(Stueck(text, bild, datei.name))
        self.laengstes = max((len(t) for t in self.varianten), default=1)

    def zerlegen(self, text):
        """Teilt einen Text in Stücke auf, längste passende zuerst.
        Gibt (liste, fehlende) zurück. Liste enthält Texte der Stücke oder " " für Leerraum.
        fehlende ist eine Liste von (position, zeichen) für Zeichen ohne Vorlage."""
        teile, fehlende, i = [], [], 0
        while i < len(text):
            if text[i].isspace():
                teile.append(" ")
                i += 1
                continue
            for laenge in range(min(self.laengstes, len(text) - i), 0, -1):
                kandidat = text[i:i + laenge]
                if kandidat in self.varianten:
                    teile.append(kandidat)
                    i += laenge
                    break
            else:
                fehlende.append((i, text[i]))
                teile.append(None)
                i += 1
        return teile, fehlende

    def waehle(self, text, zufall):
        """Wählt zufällig eine Variante, aber nie dieselbe wie beim letzten Mal."""
        moeglich = self.varianten[text]
        letzte = self.zuletzt.get(text)
        if len(moeglich) > 1 and letzte is not None:
            moeglich = [s for s in moeglich if s is not letzte]
        stueck = zufall.choice(moeglich)
        self.zuletzt[text] = stueck
        return stueck

    def nur_eine_variante(self, teile):
        """Zeichen im Text, für die es nur eine Variante gibt (dann wiederholt sie sich)."""
        return sorted({t for t in teile if t and t != " " and len(self.varianten[t]) == 1})
