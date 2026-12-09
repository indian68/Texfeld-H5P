#!/usr/bin/env python3
"""Erzeugt Bild-Slider als HTML aus Bildern und PDFs.

Beispiele:

    python3 slider_erstellen.py lernkarten/ --titel "Lernkarten"
    python3 slider_erstellen.py skript.pdf deckblatt.png --name kapitel1 --format zip
    python3 slider_erstellen.py --stapel alle_slider/ --ausgabe fertig/

Bilder (PNG, JPG, GIF, WebP, SVG) brauchen keine Zusatzpakete.
Für PDFs wird PyMuPDF benötigt:  pip install pymupdf
"""
import argparse
import base64
import csv
import html
import io
import json
import re
import shutil
import sys
import unicodedata
import zipfile
from pathlib import Path

VORLAGE = Path(__file__).resolve().parent / "vorlage"

# Größe des Sliders (max-width/max-height aus slider.css)
BOX_W = 1000
BOX_H = 600

MIME = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".gif": "image/gif", ".webp": "image/webp", ".svg": "image/svg+xml",
}


class Fehler(Exception):
    pass


def natuerlich(text):
    """Sortierschlüssel: 'bild2' vor 'bild10'."""
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(text))]


def slug(text):
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("Ä", "Ae"), ("Ö", "Oe"), ("Ü", "Ue"), ("ß", "ss")):
        text = text.replace(a, b)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^A-Za-z0-9_-]+", "_", text).strip("_")


def ohne_nummer(stem):
    return re.sub(r"^\d+[\s._-]*", "", stem)


def alt_aus_name(stem):
    """'01_Lernkarte_AufgabenRW' -> 'Lernkarte AufgabenRW'"""
    text = re.sub(r"\s+", " ", ohne_nummer(stem).replace("_", " ")).strip()
    return text or stem


def js_string(text):
    return json.dumps(str(text), ensure_ascii=False).replace("<", "\\u003c")


def lade_texte(pfad):
    """CSV mit den Spalten 'datei', 'titel' und/oder 'alt' (Komma oder Semikolon).

    Liefert {dateiname in Kleinbuchstaben: {"titel": ..., "alt": ...}}.
    Einzelne PDF-Seiten werden als 'skript.pdf#3' angegeben. Eine CSV, die das
    Browser-Tool gespeichert hat (Spalten nr;datei;titel;alt), funktioniert auch.
    """
    if not pfad:
        return {}
    roh = Path(pfad).read_text(encoding="utf-8-sig")
    erste = roh.splitlines()[0] if roh.strip() else ""
    trenner = ";" if erste.count(";") >= erste.count(",") else ","
    texte = {}
    for zeile in csv.DictReader(io.StringIO(roh), delimiter=trenner):
        zeile = {(k or "").strip().lower(): (v or "").strip() for k, v in zeile.items()}
        datei = zeile.get("datei", "").lower()
        if not datei:
            continue
        # Browser-Tool schreibt "skript.pdf, Seite 3"
        datei = re.sub(r",\s*seite\s*(\d+)$", r"#\1", datei)
        texte[datei] = {"titel": zeile.get("titel", ""), "alt": zeile.get("alt", "")}
    return texte


def texte_fuer(texte, schluessel, standard_titel, ersatz=None, zusatz=""):
    """Titel und ALT-Text aus der CSV oder der Standard-Titel (ALT-Text leer = wie Titel).

    Für PDF-Seiten gilt zuerst 'skript.pdf#3'; sonst der Titel von 'skript.pdf' plus
    Seitenzusatz.
    """
    eintrag = texte.get(schluessel)
    if eintrag:
        return eintrag["titel"] or standard_titel, eintrag["alt"]
    allgemein = texte.get(ersatz) if ersatz else None
    if allgemein and allgemein["titel"]:
        return allgemein["titel"] + zusatz, ""
    return standard_titel, ""


def pdf_seiten(pfad, faktor, mime):
    """Rendert jede PDF-Seite passend zur Slider-Größe und liefert (bytes, breite, höhe)."""
    try:
        import pymupdf as fitz
    except ImportError:
        try:
            import fitz  # ältere PyMuPDF-Versionen
        except ImportError:
            raise Fehler("Für PDFs wird PyMuPDF benötigt:  pip install pymupdf")
    with fitz.open(pfad) as doc:
        if doc.needs_pass:
            raise Fehler(f"{pfad.name}: PDF ist passwortgeschützt")
        for seite in doc:
            r = seite.rect
            z = min(BOX_W * faktor / r.width, BOX_H * faktor / r.height)
            pix = seite.get_pixmap(matrix=fitz.Matrix(z, z), alpha=False)
            daten = pix.tobytes("jpeg", jpg_quality=90) if mime == "image/jpeg" else pix.tobytes("png")
            yield daten, pix.width, pix.height


def sammle_dateien(eingaben):
    """Ordner werden zu ihren Bild-/PDF-Dateien (natürlich sortiert) aufgelöst."""
    dateien = []
    for eingabe in eingaben:
        p = Path(eingabe)
        if p.is_dir():
            inhalt = [f for f in p.iterdir()
                      if f.is_file() and (f.suffix.lower() in MIME or f.suffix.lower() == ".pdf")]
            dateien.extend(sorted(inhalt, key=lambda f: natuerlich(f.name)))
        elif p.is_file():
            dateien.append(p)
        else:
            raise Fehler(f"Nicht gefunden: {eingabe}")
    return dateien


def lade_slides(dateien, args, texte):
    """Liefert eine Liste von Slides: dict(daten, mime, ext, basis, titel, alt)."""
    slides = []
    pdf_mime = "image/jpeg" if args.pdf_format == "jpg" else "image/png"
    for datei in dateien:
        endung = datei.suffix.lower()
        if endung == ".pdf":
            seiten = list(pdf_seiten(datei, args.pdf_qualitaet, pdf_mime))
            for nr, (daten, _, _) in enumerate(seiten, 1):
                mehrere = len(seiten) > 1
                zusatz = f" – Seite {nr}" if mehrere else ""
                titel, alt = texte_fuer(
                    texte,
                    f"{datei.name}#{nr}".lower() if mehrere else datei.name.lower(),
                    alt_aus_name(datei.stem) + zusatz,
                    datei.name.lower() if mehrere else None,
                    zusatz,
                )
                slides.append({
                    "daten": daten, "mime": pdf_mime,
                    "ext": "jpg" if pdf_mime == "image/jpeg" else "png",
                    "basis": (slug(datei.stem) or "seite") + (f"_S{nr:02d}" if mehrere else ""),
                    "titel": titel, "alt": alt,
                })
        elif endung in MIME:
            slides.append({
                "daten": datei.read_bytes(), "mime": MIME[endung],
                "ext": "jpg" if endung == ".jpeg" else endung[1:],
                "basis": slug(ohne_nummer(datei.stem)) or "bild",
            })
            slides[-1]["titel"], slides[-1]["alt"] = texte_fuer(
                texte, datei.name.lower(), alt_aus_name(datei.stem))
        else:
            print(f"  übersprungen (Dateityp nicht unterstützt): {datei.name}", file=sys.stderr)
    return slides


def images_skript(eintraege):
    """eintraege: Liste von (src, titel, alt); leerer ALT-Text = Titel."""
    zeilen = [
        f"{{src: {js_string(src)}, titel: {js_string(titel)}, alt: {js_string(alt or titel)}}}"
        for src, titel, alt in eintraege
    ]
    return "const images = [\n" + ",\n".join(zeilen) + "\n];"


def baue_seite(eintraege, inline, titel, zaehler, schliessen, inhalt, tooltip):
    """Füllt vorlage/index.html. inline=True: alles in einer Datei."""
    css = (VORLAGE / "slider.css").read_text(encoding="utf-8")
    js = (VORLAGE / "slider.js").read_text(encoding="utf-8")
    seite = (VORLAGE / "index.html").read_text(encoding="utf-8")
    werte = {
        "TITEL": html.escape(titel or "Slider"),
        "STYLE": f"<style>\n{css}</style>" if inline else '<link rel="stylesheet" href="slider.css">',
        "HEADER": f'<div class="header">\n <h1>{html.escape(titel)}</h1>\n</div>\n' if titel else "",
        "ZAEHLER": ' <div class="counter" id="counter" aria-live="polite"></div>' if zaehler else "",
        "INHALT": (VORLAGE / "inhalt.html").read_text(encoding="utf-8").rstrip("\n") if inhalt else "",
        "TOOLTIP": ' <div class="alt-tooltip" id="altTooltip" aria-hidden="true"></div>' if tooltip else "",
        "FOOTER": (
            '\n<div class="footer">\n <p id="close" onclick="window.close();">&#10006; schließen</p>\n</div>\n'
            if schliessen else ""
        ),
        "SKRIPTE": (
            f"<script>\n{images_skript(eintraege)}\n</script>\n<script>\n{js}</script>"
            if inline else
            '<script src="lernkartenContainer.js"></script>\n<script src="slider.js"></script>'
        ),
    }
    return re.sub(r"\{\{([A-Z]+)\}\}", lambda m: werte.get(m.group(1), m.group(0)), seite)


def ordner_dateien(slides, titel, zaehler, schliessen, inhalt, tooltip):
    """Dateien der Ordnerstruktur als {relativer Pfad: bytes}."""
    stellen = max(2, len(str(len(slides))))
    namen = [f"images/{i:0{stellen}d}_{s['basis']}.{s['ext']}" for i, s in enumerate(slides, 1)]
    eintraege = [(n, s["titel"], s["alt"]) for n, s in zip(namen, slides)]
    container = (
        "// Bild-URLs, Titel (Inhaltsverzeichnis) und ALT-Texte des Sliders\n"
        '// Zeilen ergänzen/entfernen: muss mit den Dateien im Ordner "images" übereinstimmen.\n'
        "// ACHTUNG: letzte Zeile immer OHNE Komma am Ende!\n"
        + images_skript(eintraege) + "\n"
    )
    dateien = {
        "index.html": baue_seite(eintraege, False, titel, zaehler, schliessen, inhalt, tooltip).encode("utf-8"),
        "slider.css": (VORLAGE / "slider.css").read_bytes(),
        "slider.js": (VORLAGE / "slider.js").read_bytes(),
        "lernkartenContainer.js": container.encode("utf-8"),
    }
    for name, s in zip(namen, slides):
        dateien[name] = s["daten"]
    return dateien


def schreibe_slider(slides, name, titel, args):
    """Schreibt einen Slider im gewünschten Format und gibt den Zielpfad zurück."""
    ausgabe = Path(args.ausgabe)
    ausgabe.mkdir(parents=True, exist_ok=True)
    zaehler = not args.ohne_zaehler
    schliessen = not args.ohne_schliessen
    inhalt = not args.ohne_inhalt
    tooltip = not args.ohne_tooltip

    if args.format == "html":
        eintraege = [
            (f"data:{s['mime']};base64,{base64.b64encode(s['daten']).decode('ascii')}", s["titel"], s["alt"])
            for s in slides
        ]
        ziel = ausgabe / f"{name}.html"
        ziel.write_text(baue_seite(eintraege, True, titel, zaehler, schliessen, inhalt, tooltip), encoding="utf-8")
        return ziel

    dateien = ordner_dateien(slides, titel, zaehler, schliessen, inhalt, tooltip)
    if args.format == "zip":
        ziel = ausgabe / f"{name}.zip"
        with zipfile.ZipFile(ziel, "w", zipfile.ZIP_STORED) as z:
            for rel, daten in dateien.items():
                z.writestr(f"{name}/{rel}", daten)
        return ziel

    ziel = ausgabe / name
    if (ziel / "images").is_dir():
        shutil.rmtree(ziel / "images")  # alte Bilder eines früheren Laufs entfernen
    for rel, daten in dateien.items():
        pfad = ziel / rel
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_bytes(daten)
    return ziel


def erstelle(eingaben, name, titel, args, alt_texte):
    dateien = sammle_dateien(eingaben)
    slides = lade_slides(dateien, args, alt_texte)
    if not slides:
        raise Fehler(f"{name}: keine Bilder oder PDFs gefunden")
    ziel = schreibe_slider(slides, name, titel, args)
    groesse = ziel.stat().st_size if ziel.is_file() else sum(f.stat().st_size for f in ziel.rglob("*") if f.is_file())
    print(f"OK      {ziel}  ({len(slides)} Slides, {groesse / 1024 / 1024:.1f} MB)")


def main():
    parser = argparse.ArgumentParser(
        description="Erzeugt Bild-Slider (HTML) aus Bildern und PDFs.",
        epilog="Für PDFs wird PyMuPDF benötigt: pip install pymupdf",
    )
    parser.add_argument("eingaben", nargs="*", help="Bilder, PDFs oder Ordner (in dieser Reihenfolge)")
    parser.add_argument("--titel", default="Lernkarten", help='Überschrift über dem Slider, "" = kein Titel')
    parser.add_argument("--name", help="Name der Ausgabedatei ohne Endung (Standard: aus Eingabe abgeleitet)")
    parser.add_argument("--format", choices=["html", "zip", "ordner"], default="html",
                        help="html = eine Datei (Standard), zip/ordner = index.html + images/")
    parser.add_argument("--ausgabe", default=".", help="Zielordner (Standard: aktueller Ordner)")
    parser.add_argument("--stapel", metavar="ORDNER",
                        help="jeder Unterordner und jede PDF direkt in ORDNER wird ein eigener Slider")
    parser.add_argument("--texte", metavar="CSV",
                        help="CSV mit Spalten datei,titel,alt für eigene Titel und ALT-Texte")
    parser.add_argument("--ohne-inhalt", action="store_true", help="kein Inhaltsverzeichnis anzeigen")
    parser.add_argument("--ohne-tooltip", action="store_true", help="ALT-Text nicht bei Mouse-Over anzeigen")
    parser.add_argument("--ohne-zaehler", action="store_true", help='keinen Seitenzähler ("3 / 19") anzeigen')
    parser.add_argument("--ohne-schliessen", action="store_true", help='"✖ schließen" nicht anzeigen')
    parser.add_argument("--pdf-format", choices=["png", "jpg"], default="png",
                        help="Bildformat für PDF-Seiten (png = scharf, jpg = kleiner)")
    parser.add_argument("--pdf-qualitaet", type=int, choices=[2, 3], default=2,
                        help="2 = bis 2000x1200 px (Standard), 3 = bis 3000x1800 px")
    args = parser.parse_args()

    if bool(args.stapel) == bool(args.eingaben):
        parser.error("Entweder Dateien/Ordner angeben oder --stapel ORDNER verwenden.")

    fehler = 0
    try:
        alt_texte = lade_texte(args.texte)
        if args.stapel:
            if args.name:
                parser.error("--name kann nicht zusammen mit --stapel verwendet werden.")
            basis = Path(args.stapel)
            if not basis.is_dir():
                raise Fehler(f"Kein Ordner: {args.stapel}")
            ziel_ordner = Path(args.ausgabe).resolve()
            auftraege = sorted(
                (p for p in basis.iterdir()
                 if (p.is_dir() and p.resolve() != ziel_ordner and not p.name.startswith("."))
                 or (p.is_file() and p.suffix.lower() == ".pdf")),
                key=lambda p: natuerlich(p.name),
            )
            if not auftraege:
                raise Fehler(f"{basis}: keine Unterordner oder PDFs gefunden")
            for auftrag in auftraege:
                name = slug(auftrag.stem if auftrag.is_file() else auftrag.name) or "slider"
                try:
                    erstelle([auftrag], name, args.titel, args, alt_texte)
                except Fehler as e:
                    fehler += 1
                    print(f"FEHLER  {e}", file=sys.stderr)
            print(f"\nFertig: {len(auftraege) - fehler} von {len(auftraege)} Slidern erstellt.")
        else:
            erste = Path(args.eingaben[0])
            name = slug(args.name or "") or slug(erste.stem if erste.is_file() else erste.resolve().name) or "slider"
            erstelle(args.eingaben, name, args.titel, args, alt_texte)
    except Fehler as e:
        print(f"FEHLER  {e}", file=sys.stderr)
        return 1
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
