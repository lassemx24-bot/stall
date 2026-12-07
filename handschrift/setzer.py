"""Der Setzer: legt fest, wo jedes Zeichen hinkommt, und zeichnet es.

Teil 1: eine Zeile. Teil 2 baut darauf auf: setze_zeile() wird pro Zeile
aufgerufen, breite_messen() hilft beim Zeilenumbruch, zeichne() bekommt
später Seitengröße und Hintergrund dazu.
"""

from dataclasses import dataclass

from PIL import Image, ImageColor

from zeichensatz import GRUNDLINIE


@dataclass
class Platzierung:
    bild: Image.Image   # fertig vergrößert/gedreht, nur Deckkraft (Alpha) zählt
    x: int              # linke Kante
    y: int              # obere Kante


def _zufall_pm(zufall, wert):
    """Zufallszahl zwischen -wert und +wert."""
    return zufall.uniform(-wert, wert)


def _verformen(stueck, faktor, winkel):
    bild = stueck.bild
    if faktor != 1.0:
        bild = bild.resize((max(1, round(bild.width * faktor)), max(1, round(bild.height * faktor))),
                           Image.LANCZOS)
    rand = 12  # Platz, damit beim Drehen nichts abgeschnitten wird
    gross = Image.new("RGBA", (bild.width + 2 * rand, bild.height), (0, 0, 0, 0))
    gross.paste(bild, (rand, 0))
    if winkel:
        gross = gross.rotate(winkel, resample=Image.BICUBIC,
                             center=(gross.width / 2, GRUNDLINIE * faktor))
    return gross, rand


def setze_zeile(teile, zeichensatz, einst, zufall, x_start=0, grundlinie_y=0):
    """Ordnet die Teile einer Zeile an. teile kommt von Zeichensatz.zerlegen().
    Gibt (platzierungen, x_ende) zurück."""
    schrift, schw = einst["schrift"], einst["schwankung"]
    st = schw["staerke"]
    groesse = schrift["groesse"]
    x, wanderung, platzierungen = float(x_start), 0.0, []
    for teil in teile:
        if teil == " ":
            x += schrift["wortabstand"] * groesse * (1 + _zufall_pm(zufall, 0.15 * st))
            continue
        if teil is None:  # fehlendes Zeichen (nur bei fehlende_zeichen: luecke)
            x += schrift["wortabstand"] * groesse
            continue
        stueck = zeichensatz.waehle(teil, zufall)
        faktor = groesse * (1 + _zufall_pm(zufall, schw["groesse"] * st))
        winkel = _zufall_pm(zufall, schw["neigung"] * st)
        # Zeile wandert langsam auf und ab, bleibt aber in den Grenzen
        grenze = schw["zeilenhoehe"] * st
        wanderung = max(-grenze, min(grenze, wanderung + zufall.gauss(0, 0.35 * st)))
        dy = (wanderung + _zufall_pm(zufall, schw["hoehe_einzeln"] * st)) * groesse
        bild, rand = _verformen(stueck, faktor, winkel)
        oben = grundlinie_y + dy - GRUNDLINIE * faktor
        platzierungen.append(Platzierung(bild, round(x - rand), round(oben)))
        x += stueck.bild.width * faktor + (schrift["zeichenabstand"] + _zufall_pm(zufall, schw["abstand"] * st)) * groesse
    return platzierungen, x


def zeichne(platzierungen, farbe, rand=30, hintergrund="white"):
    """Zeichnet alle Platzierungen auf ein Bild, das genau so groß ist wie nötig."""
    kanten = [p.bild.getbbox() for p in platzierungen]
    links = min(p.x + k[0] for p, k in zip(platzierungen, kanten) if k)
    oben = min(p.y + k[1] for p, k in zip(platzierungen, kanten) if k)
    rechts = max(p.x + k[2] for p, k in zip(platzierungen, kanten) if k)
    unten = max(p.y + k[3] for p, k in zip(platzierungen, kanten) if k)
    breite, hoehe = rechts - links + 2 * rand, unten - oben + 2 * rand
    seite = Image.new("RGBA", (breite, hoehe), hintergrund)
    rgb = ImageColor.getrgb(farbe)
    for p in platzierungen:
        stift = Image.new("RGBA", p.bild.size, rgb + (0,))
        stift.putalpha(p.bild.getchannel("A"))
        seite.alpha_composite(stift, (p.x - links + rand, p.y - oben + rand))
    return seite.convert("RGB")
