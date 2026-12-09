# Slider-Generator

Erzeugt aus beliebigen Bildern und PDFs einen Bild-Slider als HTML – in genau
der Form und Größe des bestehenden Lernkarten-Sliders (weiße Fläche mit
abgerundeten Ecken, max. 1000 × 600 px, Pfeile links/rechts, passt sich
kleineren Bildschirmen an).

Zusätzlich zum Original: Blättern mit Pfeiltasten und per Wischen,
Seitenzähler („3 / 19“), frei wählbarer Titel, **Inhaltsverzeichnis** zum
direkten Springen zu jeder Lernkarte und **ALT-Texte** für jedes Bild, die
auf Wunsch auch als Tooltip beim Überfahren mit der Maus erscheinen.

### Inhaltsverzeichnis im Slider

Oben links im Slider sitzt der Knopf **☰ Inhalt**. Er öffnet von links eine
Liste aller Lernkarten (Nummer, kleines Vorschaubild, Titel); ein Klick springt
direkt zur gewählten Karte. Ab 9 Karten gibt es oben ein Suchfeld. Bedienung per
Tastatur: Pfeil hoch/runter, Enter, Esc schließt. Abschaltbar.

### ALT-Text als Tooltip

Bleibt die Maus kurz (0,4 s) auf dem Bild, erscheint der ALT-Text in einem
dunklen Kästchen neben dem Mauszeiger. Es folgt der Maus, verschwindet auf dem
weißen Rand, über den Pfeilen, beim Blättern und bei geöffnetem
Inhaltsverzeichnis. Auf Touch-Geräten gibt es keinen Tooltip. Abschaltbar.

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
   entfernen. Je Slide gibt es zwei Felder:
   - **Titel** – erscheint im Inhaltsverzeichnis (Vorschlag aus dem Dateinamen)
   - **ALT-Text** – Bildbeschreibung für Screenreader; leer = wie Titel

   Bei vielen Karten bequemer: **„Titel/ALT-Texte als CSV speichern“**, in Excel
   ausfüllen, als CSV speichern und mit **„… aus CSV laden“** zurückholen
   (Zuordnung über die Spalte `nr`).
4. Titel und Dateinamen eintragen, Vorschau prüfen.
5. Herunterladen:
   - **Eine HTML-Datei** – alles ist in einer Datei eingebettet; sie läuft
     überall sofort.
   - **ZIP mit Ordnerstruktur** – `index.html`, `slider.css`, `slider.js`,
     `lernkartenContainer.js` und `images/`; zum Hochladen auf einen Webserver.
     Bilder lassen sich später austauschen, indem `images/` und
     `lernkartenContainer.js` angepasst werden.

Mehrere Dateien werden nach Dateinamen sortiert (`2_…` vor `10_…`); eine
führende Nummer wie `01_` wird für den Titel-Vorschlag entfernt.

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
| `--texte datei.csv` | eigene Titel und ALT-Texte (siehe unten) |
| `--ohne-inhalt` | kein Inhaltsverzeichnis |
| `--ohne-tooltip` | ALT-Text nicht bei Mouse-Over anzeigen |
| `--ohne-zaehler` | keinen Seitenzähler anzeigen |
| `--ohne-schliessen` | „✖ schließen“ nicht anzeigen |
| `--pdf-format png\|jpg` | Bildformat für PDF-Seiten |
| `--pdf-qualitaet 2\|3` | 2 = bis 2000 × 1200 px, 3 = bis 3000 × 1800 px |

Anders als das Browser-Tool verkleinert das Skript übergroße Bilder nicht.

**Titel und ALT-Texte per CSV** (Komma oder Semikolon, z. B. aus Excel):

```csv
datei;titel;alt
01_Lernkarte_AufgabenRW.png;Aufgaben des Rechnungswesens;Mindmap mit den vier Aufgaben …
skript.pdf;Übungsskript;
skript.pdf#2;Sonderseite;Tabelle mit …
```

- Leerer Titel → Vorschlag aus dem Dateinamen; leerer ALT-Text → wie Titel.
- `skript.pdf` setzt den Titel für alle Seiten („Übungsskript – Seite 1“ …),
  `skript.pdf#2` gilt nur für Seite 2.
- Eine im Browser-Tool gespeicherte CSV funktioniert hier ebenfalls.

## Hinweise

- Bilder werden immer vollständig gezeigt (nie beschnitten). Querformat nutzt
  die Fläche am besten; hochformatige PDF-Seiten werden entsprechend schmal.
- Der Knopf „☰ Inhalt“ liegt oben links über dem Bild, der Seitenzähler unten
  mittig. Beide können bei Bildern, die bis an den Rand reichen, etwas
  verdecken – bei Bedarf abschalten.
- „✖ schließen“ funktioniert wie im Original nur, wenn der Slider von einer
  anderen Seite als neues Fenster geöffnet wurde.

## Aufbau (für Anpassungen)

- `vorlage/` – Aussehen und Verhalten des Sliders (`slider.css`, `slider.js`,
  `index.html`, `inhalt.html` für das Inhaltsverzeichnis). Beide Werkzeuge
  verwenden diese Vorlage.
- In `lernkartenContainer.js` (ZIP/Ordner) steht je Karte
  `{src: "…", titel: "…", alt: "…"}` – dort lassen sich Titel und ALT-Texte auch
  nachträglich ändern.
- `src/tool.html` – Quelltext des Browser-Tools; `src/vendor/` enthält PDF.js
  3.11.174 (Apache-2.0-Lizenz) zum Lesen von PDFs.
- Nach Änderungen an `vorlage/` oder `src/tool.html` das Browser-Tool neu
  bauen:

```bash
python3 src/build.py
```
