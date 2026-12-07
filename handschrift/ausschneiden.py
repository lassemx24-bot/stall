"""Schneidet die Zeichen aus den Schriftproben aus.

Aufruf:  python ausschneiden.py

Für jedes Probenblatt gibt es in plaene/ eine Datei, die sagt, welche Zeichen
in welcher Zeile stehen. Das Programm
  1. findet alle zusammenhängenden Striche im Bild,
  2. fasst Striche zu Zeichen zusammen (z. B. i-Punkt + Strich, Ä + Pünktchen),
  3. prüft, ob die Anzahl zum Plan passt,
  4. schneidet jedes Zeichen aus, macht den Hintergrund durchsichtig,
     richtet es auf die Grundlinie aus und speichert es in ausschnitte/,
  5. erstellt eine Übersicht aller Ausschnitte: ausgabe/uebersicht.png
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from zeichensatz import BILD_HOEHE, GRUNDLINIE, dateiname

ORDNER = Path(__file__).resolve().parent
TINTE_SCHWELLE = 170      # dunkler als das zählt als Schrift
PUNKT_GROESSE = 14        # Striche bis zu dieser Größe gelten als Punkt (i-Punkt, Umlaut, ...)
PUNKT_ABSTAND = 15        # so nah muss ein Punkt an seinem Buchstaben sein
UEBERLAPP = 0.4           # Striche, die sich waagerecht so stark überdecken, gehören zusammen


def striche_finden(tinte):
    """Gibt jedem zusammenhängenden Strich eine Nummer (0 = Hintergrund)."""
    hoehe, breite = tinte.shape
    nummern = np.zeros(tinte.shape, dtype=np.int32)
    anzahl = 0
    for y0, x0 in zip(*np.nonzero(tinte)):
        if nummern[y0, x0]:
            continue
        anzahl += 1
        nummern[y0, x0] = anzahl
        stapel = [(y0, x0)]
        while stapel:
            y, x = stapel.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < hoehe and 0 <= xx < breite and tinte[yy, xx] and not nummern[yy, xx]:
                        nummern[yy, xx] = anzahl
                        stapel.append((yy, xx))
    return nummern, anzahl


def naechster_strich(nummern, x, y, radius=20):
    ausschnitt = nummern[max(0, y - radius):y + radius, max(0, x - radius):x + radius]
    ys, xs = np.nonzero(ausschnitt)
    if len(ys) == 0:
        sys.exit(f"Fehler im Plan: bei ({x}, {y}) ist kein Strich.")
    i = np.argmin((ys - radius) ** 2 + (xs - radius) ** 2)
    return ausschnitt[ys[i], xs[i]]


class Gruppe:
    """Ein oder mehrere Striche, die zusammen ein Zeichen bilden."""

    def __init__(self, striche, rahmen):
        self.striche = set(striche)
        self.x0, self.y0, self.x1, self.y1 = rahmen

    def vereinigen(self, andere):
        self.striche |= andere.striche
        self.x0, self.y0 = min(self.x0, andere.x0), min(self.y0, andere.y0)
        self.x1, self.y1 = max(self.x1, andere.x1), max(self.y1, andere.y1)

    @property
    def breite(self):
        return self.x1 - self.x0 + 1

    @property
    def hoehe(self):
        return self.y1 - self.y0 + 1

    def ist_punkt(self):
        return self.breite <= PUNKT_GROESSE and self.hoehe <= PUNKT_GROESSE


def waagerechter_ueberlapp(a, b):
    return min(a.x1, b.x1) - max(a.x0, b.x0) + 1


def senkrechter_abstand(a, b):
    return max(a.y0 - b.y1, b.y0 - a.y1)


def blatt_verarbeiten(plan_datei, nummern_start):
    plan = json.loads(plan_datei.read_text(encoding="utf-8"))
    grau = np.asarray(Image.open(ORDNER / plan["bild"]).convert("L")).astype(np.int32)
    tinte = grau < TINTE_SCHWELLE
    nummern, anzahl = striche_finden(tinte)

    # Striche, die sich berühren, obwohl sie zu verschiedenen Zeichen gehören, auftrennen
    for t in plan.get("trennen", []):
        n = naechster_strich(nummern, *t["strich_bei"])
        anzahl += 1
        maske = nummern == n
        if "waagerecht_bei_y" in t:
            maske[:t["waagerecht_bei_y"], :] = False
        else:
            maske[:, :t["senkrecht_bei_x"]] = False
        nummern[maske] = anzahl

    # Striche, die zusammengehören, aber nicht automatisch erkannt werden
    for punkte in plan.get("zusammenfassen", []):
        erster = naechster_strich(nummern, *punkte[0])
        for punkt in punkte[1:]:
            nummern[nummern == naechster_strich(nummern, *punkt)] = erster

    gruppen = []
    for n in range(1, anzahl + 1):
        ys, xs = np.nonzero(nummern == n)
        if len(ys):
            gruppen.append(Gruppe([n], (xs.min(), ys.min(), xs.max(), ys.max())))

    # Punkte an den nächsten Buchstaben darüber/darunter hängen
    punkte = [g for g in gruppen if g.ist_punkt()]
    for p in punkte:
        kandidaten = [g for g in gruppen if g is not p and waagerechter_ueberlapp(p, g) > -2
                      and senkrechter_abstand(p, g) <= PUNKT_ABSTAND]
        if kandidaten:
            ziel = min(kandidaten, key=lambda g: senkrechter_abstand(p, g))
            ziel.vereinigen(p)
            gruppen.remove(p)

    ergebnisse = []
    for zeile_nr, zeile in enumerate(plan["zeilen"], start=1):
        erwartet = zeile["zeichen"].split()
        in_zeile = [g for g in gruppen if zeile["oben"] <= (g.y0 + g.y1) / 2 < zeile["unten"]]
        in_zeile.sort(key=lambda g: g.x0)
        # Teile eines Zeichens zusammenfassen (z. B. E mit extra Querstrich, Anführungszeichen)
        zusammen = []
        for g in in_zeile:
            vorher = zusammen[-1] if zusammen else None
            if vorher and (
                waagerechter_ueberlapp(vorher, g) >= UEBERLAPP * min(vorher.breite, g.breite)
                or ((vorher.ist_punkt() or g.ist_punkt()) and waagerechter_ueberlapp(vorher, g) > -7)
                or (max(vorher.hoehe, g.hoehe) <= 25 and max(vorher.breite, g.breite) <= 15
                    and waagerechter_ueberlapp(vorher, g) > -5
                    and senkrechter_abstand(vorher, g) < 0)
            ):
                vorher.vereinigen(g)
            else:
                zusammen.append(g)
        if len(zusammen) != len(erwartet):
            print(f"Zeile {zeile_nr}: {len(zusammen)} Zeichen gefunden, laut Plan {len(erwartet)}.")
            for i, g in enumerate(zusammen):
                print(f"  {i:2d}  {erwartet[i] if i < len(erwartet) else '?'}  x={g.x0}-{g.x1} y={g.y0}-{g.y1}")
            sys.exit("Abbruch: Plan und Bild passen nicht zusammen.")
        grundlinie = grundlinie_berechnen(zusammen, erwartet, plan["unterlaengen"])
        for zeichen, g in zip(erwartet, zusammen):
            ergebnisse.append((zeichen, ausschneiden(g, grau, nummern, grundlinie)))
    return ergebnisse


def grundlinie_berechnen(gruppen, zeichen, unterlaengen):
    """Die Grundlinie (Linie, auf der die Buchstaben sitzen) als leicht schräge Gerade.
    Berechnet aus der Unterkante aller Buchstaben und Ziffern ohne Unterlänge."""
    punkte = [((g.x0 + g.x1) / 2, g.y1) for g, z in zip(gruppen, zeichen)
              if z.isalnum() and z not in unterlaengen]
    x = np.array([p[0] for p in punkte])
    y = np.array([p[1] for p in punkte])
    for _ in range(3):  # Ausreißer schrittweise entfernen
        steigung, achse = np.polyfit(x, y, 1)
        steigung = float(np.clip(steigung, -0.02, 0.02))
        achse = float(np.median(y - steigung * x))
        rest = np.abs(y - (achse + steigung * x))
        behalten = rest <= max(4, np.percentile(rest, 80))
        x, y = x[behalten], y[behalten]
    return lambda xpos: achse + steigung * xpos


def ausschneiden(g, grau, nummern, grundlinie):
    """Schneidet ein Zeichen aus: durchsichtiger Hintergrund, Grundlinie bei GRUNDLINIE."""
    rand = 2
    x0, y0, x1, y1 = g.x0 - rand, g.y0 - rand, g.x1 + rand + 1, g.y1 + rand + 1
    teil_n = nummern[y0:y1, x0:x1]
    teil_grau = grau[y0:y1, x0:x1]
    eigen = np.isin(teil_n, list(g.striche))
    # 1 Pixel Rand dazunehmen, damit die weichen Kanten erhalten bleiben
    weich = eigen.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            weich |= np.roll(np.roll(eigen, dy, 0), dx, 1)
    weich &= (teil_n == 0) | eigen
    deckkraft = np.clip((255 - teil_grau) * 255 // 215, 0, 255) * weich
    rgba = np.zeros(teil_grau.shape + (4,), dtype=np.uint8)
    rgba[..., 3] = deckkraft
    stueck = Image.fromarray(rgba, "RGBA")

    basis = int(round(grundlinie((g.x0 + g.x1) / 2)))
    oben = GRUNDLINIE - (basis - y0)
    if oben < 0 or oben + stueck.height > BILD_HOEHE:
        print(f"Warnung: Zeichen bei x={g.x0}, y={g.y0} passt nicht ganz in den Rahmen.")
    bild = Image.new("RGBA", (stueck.width, BILD_HOEHE), (0, 0, 0, 0))
    bild.paste(stueck, (0, oben))
    return bild


def schrift_laden(groesse):
    for pfad in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf"]:
        if Path(pfad).exists():
            return ImageFont.truetype(pfad, groesse)
    return ImageFont.load_default(size=groesse)


def uebersicht_erstellen(gespeichert, ziel):
    """Ein großes Bild mit allen Ausschnitten und ihren Dateinamen."""
    oben_zeigen, unten_zeigen = 70, 200       # sichtbarer Bereich der Ausschnitte
    nach_zeichen = {}
    for zeichen, datei, bild in gespeichert:
        nach_zeichen.setdefault(zeichen, []).append((datei, bild))
    zelle_b = max(b.width for _, _, b in gespeichert) + 16
    zelle_h = unten_zeigen - oben_zeigen + 22
    block_b = 3 * zelle_b + 50
    pro_reihe = 5
    reihen = (len(nach_zeichen) + pro_reihe - 1) // pro_reihe
    gesamt = Image.new("RGB", (pro_reihe * block_b + 20, reihen * zelle_h + 20), "white")
    d = ImageDraw.Draw(gesamt)
    gross, klein = schrift_laden(22), schrift_laden(9)
    for i, (zeichen, varianten) in enumerate(nach_zeichen.items()):
        bx = 10 + (i % pro_reihe) * block_b
        by = 10 + (i // pro_reihe) * zelle_h
        d.text((bx, by + 30), zeichen, fill=(0, 90, 200), font=gross)
        for j, (datei, bild) in enumerate(varianten):
            zx = bx + 40 + j * zelle_b
            d.rectangle((zx, by, zx + zelle_b - 6, by + unten_zeigen - oben_zeigen), outline=(225, 225, 225))
            gl = by + GRUNDLINIE - oben_zeigen
            d.line((zx, gl, zx + zelle_b - 6, gl), fill=(255, 170, 170))
            ausschnitt = bild.crop((0, oben_zeigen, bild.width, unten_zeigen))
            gesamt.paste(ausschnitt, (zx + 5, by), ausschnitt)
            d.text((zx + 2, by + unten_zeigen - oben_zeigen + 3), datei[:-4], fill=(90, 90, 90), font=klein)
    gesamt.save(ziel)


def main():
    ausschnitte = ORDNER / "ausschnitte"
    ausschnitte.mkdir(exist_ok=True)
    (ORDNER / "ausgabe").mkdir(exist_ok=True)
    alle = []
    for plan_datei in sorted((ORDNER / "plaene").glob("*.json")):
        print(f"Lese {plan_datei.name} ...")
        alle += blatt_verarbeiten(plan_datei, len(alle))
    for alt in ausschnitte.glob("*.png"):
        alt.unlink()
    zaehler, gespeichert = {}, []
    for zeichen, bild in alle:
        zaehler[zeichen] = zaehler.get(zeichen, 0) + 1
        datei = dateiname(zeichen, zaehler[zeichen])
        bild.save(ausschnitte / datei)
        gespeichert.append((zeichen, datei, bild))
    uebersicht_erstellen(gespeichert, ORDNER / "ausgabe" / "uebersicht.png")
    print(f"{len(gespeichert)} Ausschnitte für {len(zaehler)} verschiedene Zeichen gespeichert.")
    print("Übersicht: ausgabe/uebersicht.png")


if __name__ == "__main__":
    main()
