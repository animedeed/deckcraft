"""Create a searchable index of authored variants without rendering them.

Run from the engine directory: python -m lab.index OUT.json [--theme ink]
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
import importlib
import json
from pathlib import Path

from lab.run import families
from morphkit.catalog import MOTIFS, MOTION, NAVIGATION, TRANSITIONS
from morphkit.palette import CATALOG


def index(theme_name: str = "ink") -> dict:
    theme = next(entry.theme for entry in CATALOG if entry.theme.name == theme_name)
    catalog = {
        (choice.preview[0], choice.preview[1]): choice.key
        for choice in MOTIFS + MOTION + NAVIGATION + TRANSITIONS
        if choice.preview
    }
    variants, skipped, seen = [], {}, {}
    for family in families():
        try:
            items = importlib.import_module(f"lab.{family}").variants(theme)
        except ModuleNotFoundError as error:
            if error.name != "matplotlib":
                raise
            skipped[family] = "optional dependency: matplotlib"
            continue
        for variant in items:
            key = f"{family}:{variant.key}"
            scenes = [asdict(slide) for slide in variant.slides]
            for scene in scenes:
                for name in ("title", "notes", "layout", "technique"):
                    scene.pop(name)
            fingerprint = sha256(json.dumps(scenes, sort_keys=True, default=str).encode()).hexdigest()
            variants.append({
                "id": key,
                "family": family,
                "title": variant.title,
                "idea": variant.idea,
                "tags": variant.tags,
                "score": variant.score,
                "states": len(scenes),
                "transitions": sorted({slide.transition for slide in variant.slides}),
                "native_effects": sorted({effect.key for slide in variant.slides for effect in slide.fx}),
                "catalog_choice": catalog.get((family, variant.key)),
                "duplicate_of": seen.get(fingerprint),
            })
            seen.setdefault(fingerprint, key)
    return {"theme": theme_name, "families": dict(Counter(item["family"] for item in variants)),
            "skipped": skipped, "count": len(variants), "unique_states": len(seen), "variants": variants}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", type=Path)
    parser.add_argument("--theme", choices=[entry.theme.name for entry in CATALOG], default="ink")
    args = parser.parse_args()
    result = index(args.theme)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
