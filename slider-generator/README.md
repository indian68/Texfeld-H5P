# Slider-Generator

Erzeugt aus beliebigen Bildern und PDFs einen Bild-Slider als HTML – in genau
der Form und Größe des bestehenden Lernkarten-Sliders (weiße Fläche mit
abgerundeten Ecken, max. 1000 × 600 px, Pfeile links/rechts, passt sich
kleineren Bildschirmen an).

Zusätzlich zum Original: Blättern mit Pfeiltasten und per Wischen,
Seitenzähler („3 / 19“), frei wählbarer Titel.

Es gibt zwei Wege – beide liefern dasselbe Ergebnis:

| | Wofür |
|---|---|
| **`slider-generator.html`** | einzelne Slider bequem im Browser zusammenstellen, mit Vorschau |
| **`slider_erstellen.py`** | viele Slider auf einmal per Kommandozeile |

## 1. Im Browser: `slider-generator.html`

1. `slider-generator.html` herunterladen und per Doppelklick öffnen
   (keine Installation, funktioniert offline; die Dateien bleiben auf dem Rechner).
2. Bilder und/oder PDFs hineinziehen (PNG, JPG, GIF, WebP, SVG, PDF) –
   oder klicken zum Auswählen, oder Bild mit Strg+V einfügen.
   Jede PDF-Seite wird ein eigener Slide.
3. Reihenfolge per Ziehen oder mit ▲ ▼ ändern, nicht benötigte Slides mit ✕
   entfernen, Bildbeschreibungen (Alt-Texte) anpassen.
4. Titel und Dateinamen eintragen, Vorschau prüfen.
5. Herunterladen:
   - **Eine HTML-Datei** – alles ist in einer Datei eingebettet; sie läuft
     überall sofort.
   - **ZIP mit Ordnerstruktur** – `index.html`, `slider.css`, `slider.js`,
     `lernkartenContainer.js` und `images/`; zum Hochladen auf einen Webserver.
     Bilder lassen sich später austauschen, indem `images/` und
     `lernkartenContainer.js` angepasst werden.

Mehrere Dateien werden nach Dateinamen sortiert (`2_…` vor `10_…`); eine
führende Nummer wie `01_` wird für die Bildbeschreibung entfernt.

**Import-Optionen** (aufklappbar): PDF-Seiten als PNG (scharf) oder JPG
(kleiner), Auflösung Standard/Hoch, sehr große Bilder automatisch verkleinern.

## 2. Per Kommandozeile: `slider_erstellen.py`

Voraussetzungen: Python 3. Nur für PDFs zusätzlich `pip install pymupdf`.
Das Skript braucht den Ordner `vorlage/` neben sich.

```bash
python3 slider_erstellen.py lernkarten/ --titel "Lernkarten"
```

```bash
python3 slider_erstellen.py skript.pdf deckblatt.png --name kapitel1 --format zip
```

Stapelverarbeitung – jeder Unterordner und jede PDF direkt im Ordner wird ein
eigener Slider:

```bash
python3 slider_erstellen.py --stapel alle_slider/ --ausgabe fertig/
```

| Option | Bedeutung |
|---|---|
| `--titel "…"` | Überschrift (Standard: `Lernkarten`, `""` = kein Titel) |
| `--name …` | Name der Ausgabedatei ohne Endung |
| `--format html\|zip\|ordner` | eine HTML-Datei (Standard), ZIP oder entpackter Ordner |
| `--ausgabe ORDNER` | Zielordner |
| `--stapel ORDNER` | viele Slider in einem Durchlauf |
| `--texte datei.csv` | eigene Bildbeschreibungen, Spalten `datei,alt` (für PDF-Seiten `skript.pdf#3`) |
| `--ohne-zaehler` | keinen Seitenzähler anzeigen |
| `--ohne-schliessen` | „✖ schließen“ nicht anzeigen |
| `--pdf-format png\|jpg` | Bildformat für PDF-Seiten |
| `--pdf-qualitaet 2\|3` | 2 = bis 2000 × 1200 px, 3 = bis 3000 × 1800 px |

Anders als das Browser-Tool verkleinert das Skript übergroße Bilder nicht.

## Hinweise

- Bilder werden immer vollständig gezeigt (nie beschnitten). Querformat nutzt
  die Fläche am besten; hochformatige PDF-Seiten werden entsprechend schmal.
- Der Seitenzähler liegt unten mittig über dem Bild. Reicht ein Bild bis ganz
  an den unteren Rand, kann er etwas verdecken – dann einfach abschalten.
- „✖ schließen“ funktioniert wie im Original nur, wenn der Slider von einer
  anderen Seite als neues Fenster geöffnet wurde.

## Aufbau (für Anpassungen)

- `vorlage/` – Aussehen und Verhalten des Sliders (`slider.css`, `slider.js`,
  `index.html`). Beide Werkzeuge verwenden diese Vorlage.
- `src/tool.html` – Quelltext des Browser-Tools; `src/vendor/` enthält PDF.js
  3.11.174 (Apache-2.0-Lizenz) zum Lesen von PDFs.
- Nach Änderungen an `vorlage/` oder `src/tool.html` das Browser-Tool neu
  bauen:

```bash
python3 src/build.py
```
