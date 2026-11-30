"""Export a thematic chart spec as standalone HTML and editable PPTX."""
from __future__ import annotations

import argparse
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import sys

PLUGIN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLUGIN / "skills/pptx-morph/scripts"))

from morphkit import build_pptx
from morphkit.html import export_html, for_pptx
from morphkit.i18n import set_lang
from morphkit.palette import CATALOG
from morphkit.qa import fit_text, lint, xsd_available, xsd_check
from morphkit.thematic import make_chart


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    title, unit = spec["title"].strip(), spec["unit"].strip()
    if not title or not unit:
        parser.error("spec must define a nonempty title and unit")
    values = spec["values"]
    options = {key: spec[key] for key in ("motif", "layout", "motion", "treatment", "framing", "unit_scale")
               if key in spec}
    lang = spec.get("lang", "ru")
    if lang not in ("ru", "en"):
        parser.error("lang must be ru or en")
    set_lang(lang)
    palette = next((p.theme for p in CATALOG if p.theme.name == spec.get("theme", "cellar")), None)
    if palette is None:
        parser.error("unknown Deckcraft palette key")
    scenes = make_chart(values, **options)
    footer = ("Единица" if lang == "ru" else "Unit") + f" · {unit}"
    notes = footer + "\n" + "\n".join(f"{key}: {value}" for key, value in values.items())
    slides = []
    for scene in scenes:
        objects = [o.copy(txt=title) if o.name == "chart_title" else o for o in scene.objs]
        slides.append(replace(scene, title=title, notes=notes, objs=fit_text(objects, palette)))
    issues = lint(slides, palette)
    if any(issue["level"] == "error" for issue in issues):
        print(json.dumps(issues, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(1)
    files = [args.output / name for name in ("chart.html", "chart.pptx", "report.json")]
    if any(path.exists() for path in files):
        parser.error("choose an output directory without existing chart files")
    args.output.mkdir(parents=True, exist_ok=True)
    html, pptx, report = files
    export_html(slides, palette, html, title=title, ui=spec.get("show_ui"), lang=lang)
    build_pptx(for_pptx(slides), palette, pptx, title=title)
    schema = xsd_check(pptx, required=True) if xsd_available() else "skipped"
    report.write_text(json.dumps({"lint": issues, "xsd": schema, "values": values, "unit": unit,
                                 "sha256": {file.name: sha256(file.read_bytes()).hexdigest()
                                            for file in (html, pptx)}},
                                 ensure_ascii=False, indent=2), encoding="utf-8")
    if isinstance(schema, list) and schema:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
