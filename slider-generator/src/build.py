#!/usr/bin/env python3
"""Baut slider-generator.html aus src/tool.html, der Slider-Vorlage und PDF.js.

Nur nötig, wenn die Vorlage (../vorlage) oder tool.html geändert wurde:

    python3 src/build.py
"""
import json
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
VORLAGE = ROOT / "vorlage"


def js_literal(text: str) -> str:
    """JSON-String, der gefahrlos innerhalb eines <script>-Blocks stehen kann."""
    return json.dumps(text, ensure_ascii=False).replace("<", "\\u003c")


def main() -> None:
    tool = (SRC / "tool.html").read_text(encoding="utf-8")
    pdfjs = (SRC / "vendor" / "pdf.min.js").read_text(encoding="utf-8")
    worker = (SRC / "vendor" / "pdf.worker.min.js").read_text(encoding="utf-8")
    for needle in ("</script", "<!--"):
        if needle in pdfjs.lower():
            raise SystemExit(f"pdf.min.js enthält {needle!r} und kann nicht direkt eingebettet werden")

    template = {
        "html": (VORLAGE / "index.html").read_text(encoding="utf-8"),
        "css": (VORLAGE / "slider.css").read_text(encoding="utf-8"),
        "js": (VORLAGE / "slider.js").read_text(encoding="utf-8"),
        "toc": (VORLAGE / "inhalt.html").read_text(encoding="utf-8"),
    }
    replacements = {
        "/*{{PDFJS}}*/": pdfjs,
        "/*{{TEMPLATE_JSON}}*/null": js_literal_obj(template),
        "/*{{PDF_WORKER_JSON}}*/null": js_literal(worker),
    }
    for marker, value in replacements.items():
        if tool.count(marker) != 1:
            raise SystemExit(f"Marker {marker} muss genau einmal in tool.html vorkommen")
        tool = tool.replace(marker, value)

    out = ROOT / "slider-generator.html"
    out.write_text(tool, encoding="utf-8")
    print(f"{out.name} geschrieben ({out.stat().st_size / 1024:.0f} KB)")


def js_literal_obj(obj: dict) -> str:
    return "{" + ", ".join(f"{json.dumps(k)}: {js_literal(v)}" for k, v in obj.items()) + "}"


if __name__ == "__main__":
    main()
