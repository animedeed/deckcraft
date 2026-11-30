"""Theme-aware, shared-scene charts built from reusable semantic motifs.

The generator deliberately changes geometry, chart encoding, motion path and camera,
not just palettes or object IDs. The output is ordinary Morphkit ``Slide`` / ``O``
data and therefore feeds both the PowerPoint and HTML renderers.

Example::

    from morphkit.thematic import make_chart
    slides = make_chart({"Red": 120, "White": 170, "Rose": 95, "Other": 80},
                        motif="grain", layout="dots", motion="rise")

For an unfamiliar topic, ``motif`` may also be a normalized closed outline (points
in 0..1) or a factory ``(x, y, size, *, name, fill) -> O | iterable[O]``.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import Any

from .model import Cam, O, Slide, resolve
from .theme import SLIDE_H, SLIDE_W

MOTIFS = ("grain", "pylon", "drop", "vine", "book", "gear", "wave", "cell", "star", "leaf", "vessel", "node")
LAYOUTS = ("bars", "lollipop", "slope", "dots", "radial", "small_multiples", "stream", "rank")
MOTIONS = ("match", "rise", "orbit", "camera", "flow")
TREATMENTS = ("line", "solid", "hatch", "cluster", "contour", "ribbon", "twin")
FRAMINGS = ("wide", "close", "left", "right", "diagonal")
MAX_MARKS = 320
MIN_MARK_LABEL_PT = 12

_MOTIF_KINDS = {
    "grain": "tri", "pylon": "chevron", "drop": "oval", "vine": "arc",
    "book": "rect", "gear": "pent", "wave": "arc", "cell": "hex",
    "star": "chevron", "leaf": "tri", "vessel": "pent", "node": "oval",
}
_MOTIF_ROT = {"grain": 0, "pylon": 0, "drop": 0, "vine": 0, "book": 0, "gear": 0,
              "wave": 28, "cell": 30, "star": 90, "leaf": 180, "vessel": 180, "node": 45}
_CAMERAS = {
    "wide": (SLIDE_W / 2, SLIDE_H / 2, 0.94),
    "close": (SLIDE_W / 2, SLIDE_H / 2, 1.045),
    "left": (SLIDE_W / 2 - 0.42, SLIDE_H / 2, 1.0),
    "right": (SLIDE_W / 2 + 0.42, SLIDE_H / 2, 1.0),
    "diagonal": (SLIDE_W / 2 - 0.20, SLIDE_H / 2 + 0.18, 1.015),
}


def combination_count() -> int:
    """Number of built-in structural recipes (custom user motifs are open-ended)."""
    return math.prod(map(len, (MOTIFS, LAYOUTS, MOTIONS, TREATMENTS, FRAMINGS)))


def iter_variants(values: Mapping[str, int], *, motifs: Iterable[str] = MOTIFS,
                  layouts: Iterable[str] = LAYOUTS, motions: Iterable[str] = MOTIONS,
                  treatments: Iterable[str] = TREATMENTS, framings: Iterable[str] = FRAMINGS):
    """Yield ``(recipe, slides)`` lazily; all dimensions are structural, not cosmetic."""
    axes = (tuple(motifs), tuple(layouts), tuple(motions), tuple(treatments), tuple(framings))
    for motif, layout, motion, treatment, framing in itertools.product(*axes):
        recipe = dict(motif=motif, layout=layout, motion=motion, treatment=treatment, framing=framing)
        yield recipe, make_chart(values, **recipe)


def _validate(values: Mapping[str, int]) -> list[tuple[str, int]]:
    if not isinstance(values, Mapping) or not 4 <= len(values) <= 6:
        raise ValueError("values должен быть отображением из 4–6 категорий")
    out = []
    for label, value in values.items():
        if not isinstance(label, str) or not label.strip():
            raise ValueError("название каждой категории должно быть непустой строкой")
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"значение {label!r} должно быть целым числом ≥ 0")
        out.append((label.strip(), value))
    if sum(v for _, v in out) <= 0:
        raise ValueError("сумма значений должна быть больше нуля")
    return out


def _custom_mark(motif: Any, x: float, y: float, size: float, name: str, fill: str) -> list[O] | None:
    if callable(motif):
        made = motif(x, y, size, name=name, fill=fill)
        if isinstance(made, O):
            made = [made]
        made = list(made)
        if not made or any(not isinstance(o, O) for o in made):
            raise ValueError("motif factory должен вернуть O или непустую последовательность O")
        if len(made) > 16:
            raise ValueError("motif factory: максимум 16 объектов на одну отметку")
        if any(not all(math.isfinite(v) for v in (o.x, o.y, o.w, o.h)) or o.w <= 0 or o.h <= 0 for o in made):
            raise ValueError("motif factory вернул объект с некорректной или нулевой геометрией")
        return [o.copy(name=f"{name}_{i}", fill=o.fill or fill, world=True) for i, o in enumerate(made)]
    if isinstance(motif, Sequence) and not isinstance(motif, (str, bytes)):
        pts = list(motif)
        if len(pts) < 3 or len(pts) > 64:
            raise ValueError("контур motif должен содержать 3–64 точки")
        if any(not isinstance(p, Sequence) or len(p) != 2 or any(not isinstance(v, (int, float)) or not 0 <= v <= 1 for v in p) for p in pts):
            raise ValueError("точки пользовательского контура должны быть парами координат в диапазоне 0..1")
        # Native custom geometry shared by PPTX and HTML. Keeping each outline in its
        # own bounding box avoids depending on Shapely during generation.
        x0, y0, w, h = x - size / 2, y - size / 2, size, size
        return [O(name, "vec", x0, y0, w, h, fill=fill, ln="ink", lw=0.7, world=True,
                  meta={"vec": [[(float(u), float(v)) for u, v in pts]], "bbox": (0.0, 0.0, 1.0, 1.0)})]
    return None


def _mark(kind: str, name: str, x: float, y: float, size: float, fill: str, treatment: str, index: int) -> O:
    # Each family has a distinct native silhouette; size/aspect variation is structural.
    shape = _MOTIF_KINDS[kind]
    aspect = {"grain": 0.65, "pylon": 1.1, "drop": 1.0, "vine": 0.85, "book": 0.72,
              "gear": 0.93, "wave": 0.8, "cell": 1.08, "star": 1.0, "leaf": 0.62,
              "vessel": 0.92, "node": 1.16}[kind]
    h = size * aspect
    # Cluster deliberately uses a distinct hexagonal carrier so oval source motifs
    # still differ structurally from solid fill (the earlier oval alias was cosmetic).
    treatment_shape = {"line": shape, "solid": shape, "hatch": "chevron", "cluster": "hex",
                       "contour": "hex", "ribbon": "tri", "twin": "pent"}[treatment]
    if treatment == "cluster":
        h *= 0.82  # visibly compact cluster mark; avoids aliasing a native hex/cell motif.
    elif treatment == "ribbon":
        h *= 0.78  # narrowed ribbon glyph; avoids aliasing built-in triangular motifs.
    fill_role = "accent" if index % 3 else "accent2"
    line_role = "accent" if treatment in ("line", "contour") else "ink2"
    line_w = 1.25 if treatment in ("line", "contour") else 0.55
    dash = "dot" if treatment == "hatch" else ("dash" if treatment == "contour" else None)
    if treatment == "twin":
        # Twin encoding uses alternating paired marks; same count remains the unit.
        x += size * 0.12
    if kind == "grain" and treatment in ("line", "solid"):
        # A visible ear-and-stem silhouette rather than a generic bar/triangle.
        ring = [(0.50, 0.04), (0.73, 0.22), (0.58, 0.29), (0.82, 0.42), (0.62, 0.47),
                (0.77, 0.61), (0.57, 0.64), (0.62, 0.83), (0.50, 0.97), (0.38, 0.83),
                (0.43, 0.64), (0.23, 0.61), (0.38, 0.47), (0.18, 0.42), (0.42, 0.29), (0.27, 0.22)]
        return O(name, "vec", x - size / 2, y - h / 2, size, h, fill=fill_role,
                 fa=0.72 if treatment == "solid" else 0.32, ln=line_role, lw=line_w, dash=dash,
                 rot=_MOTIF_ROT[kind], z=12, world=True,
                 meta={"vec": [ring], "bbox": (0.0, 0.0, 1.0, 1.0), "semantic_unit": 1,
                       "treatment": treatment, "motif_family": kind})
    if kind == "pylon" and treatment in ("line", "solid"):
        # Pylon silhouette as one closed native vector: mast, crossarms and bracing.
        ring = [(0.47, 0.98), (0.53, 0.98), (0.58, 0.57), (0.87, 0.57), (0.87, 0.49),
                (0.57, 0.49), (0.61, 0.34), (0.95, 0.34), (0.95, 0.26), (0.63, 0.26),
                (0.56, 0.08), (0.44, 0.08), (0.37, 0.26), (0.05, 0.26), (0.05, 0.34),
                (0.39, 0.34), (0.43, 0.49), (0.13, 0.49), (0.13, 0.57), (0.42, 0.57)]
        return O(name, "vec", x - size / 2, y - h / 2, size, h, fill=fill_role,
                 fa=0.72 if treatment == "solid" else 0.24, ln=line_role, lw=line_w, dash=dash,
                 rot=_MOTIF_ROT[kind], z=12, world=True,
                 meta={"vec": [ring], "bbox": (0.0, 0.0, 1.0, 1.0), "semantic_unit": 1,
                       "treatment": treatment, "motif_family": kind})
    return O(name, treatment_shape, x - size / 2, y - h / 2, size, h, fill=fill_role,
             fa=0.20 if treatment in ("line", "contour") else 0.92,
             ln=line_role, lw=line_w, dash=dash, rot=_MOTIF_ROT[kind], z=12, world=True,
             meta={"semantic_unit": 1, "treatment": treatment, "motif_family": kind})


def _xy(layout: str, category: int, item: int, ncat: int, nitems: int, value: int, vmax: int) -> tuple[float, float]:
    left, right, top, bottom = 2.05, 11.35, 2.25, 6.10
    row_h = (bottom - top) / max(1, ncat)
    baseline = top + (category + 0.5) * row_h
    t = (item + 0.5) / max(1, nitems)
    length = 6.0 * value / max(1, vmax)
    if layout == "bars":
        return left + t * length, baseline
    if layout == "lollipop":
        return left + t * length, baseline + (0.13 if item % 2 else -0.13)
    if layout == "slope":
        return left + 0.65 + t * length, baseline + (t - 0.5) * row_h * 0.75
    if layout == "dots":
        cols = max(1, math.ceil(math.sqrt(nitems)))
        return left + (item % cols) * 0.15, baseline + (item // cols) * 0.15 - min(0.7, nitems / cols * 0.075)
    if layout == "radial":
        a = -math.pi / 2 + 2 * math.pi * t
        r = 0.55 + 2.15 * value / max(1, vmax)
        cx = (left + right) / 2 + (category - (ncat - 1) / 2) * 0.38
        return cx + r * math.cos(a), 4.2 + r * math.sin(a)
    if layout == "small_multiples":
        panel_w = 8.8 / ncat
        return 2.2 + category * panel_w + t * min(panel_w - 0.24, 0.65 + 0.48 * value / max(1, vmax)), baseline
    if layout == "stream":
        return left + t * length, baseline + math.sin(t * 2 * math.pi + category * 0.8) * row_h * 0.31
    # rank: sorted by the actual value, preserving category label separately.
    return left + t * length, baseline + ((category % 2) - 0.5) * 0.16


def make_chart(values: Mapping[str, int], *, motif: str | Sequence[tuple[float, float]] | Callable = "grain",
               layout: str = "bars", motion: str = "match", treatment: str = "line", framing: str = "wide",
               unit_scale: int | None = None, motif_name: str | None = None) -> list[Slide]:
    """Create a two-state chart whose unit marks retain Morph IDs between states.

    A mark represents ``unit_scale`` items (default: choose a scale that fits at most
    320 marks); the final mark in a category represents the exact remainder. Values
    and grand total are always printed exactly, so the bounded drawing never implies
    that an approximate mark count is the measured value. For <=320 total the scale
    is one and every mark is one item.
    """
    data = _validate(values)
    if isinstance(motif, str) and motif not in MOTIFS:
        raise ValueError(f"неизвестный мотив {motif!r}; допустимо: {', '.join(MOTIFS)}")
    if layout not in LAYOUTS or motion not in MOTIONS or treatment not in TREATMENTS or framing not in FRAMINGS:
        raise ValueError("layout, motion, treatment или framing отсутствует в каталоге thematic")
    total = sum(v for _, v in data)
    motif_label = motif_name or (motif if isinstance(motif, str) else "custom")
    if unit_scale is None:
        unit_scale = max(1, math.ceil(total / MAX_MARKS))
    if isinstance(unit_scale, bool) or not isinstance(unit_scale, int) or unit_scale < 1:
        raise ValueError("unit_scale должен быть целым числом ≥ 1")
    vmax = max(v for _, v in data)
    cam = Cam(*_CAMERAS[framing])
    anchors: list[O] = []
    marks: list[O] = []
    labels: list[O] = []
    rank = sorted(range(len(data)), key=lambda i: (-data[i][1], i)) if layout == "rank" else list(range(len(data)))
    plot_row = {data_index: row for row, data_index in enumerate(rank)}
    for ci, (label, value) in enumerate(data):
        count = math.ceil(value / unit_scale)
        nitems = max(1, count)
        row = plot_row[ci]
        x0, y0 = _xy(layout, row, 0, len(data), nitems, value, vmax)
        x1, y1 = _xy(layout, row, max(0, nitems - 1), len(data), nitems, value, vmax)
        if layout in ("bars", "lollipop", "small_multiples", "stream", "rank"):
            if layout == "small_multiples":
                base_x = 2.2 + ci * (8.8 / len(data))
                end_x = base_x + min(8.8 / len(data) - 0.24, 0.65 + 0.48 * value / max(1, vmax))
            else:
                base_x, end_x = 2.05, 2.05 + 6.0 * value / max(1, vmax)
            anchors.append(O(f"base_{ci}", "line", base_x, y0, max(0.01, end_x - base_x), 0,
                             ln="line", lw=0.6, z=2, world=True))
        for mi in range(count):
            x, y = _xy(layout, row, mi, len(data), nitems, value, vmax)
            size = 0.078 if total > 320 else 0.095
            name = f"!!unit_{ci}_{mi}"
            custom = _custom_mark(motif, x, y, size, name, "accent")
            obj = custom if custom is not None else [_mark(motif, name, x, y, size, "accent", treatment, mi)]
            marks.extend(obj)
        y = 2.25 + (row + 0.5) * (3.85 / len(data)) - 0.17
        labels.append(O(f"label_{ci}", "text", 0.75, y, 1.15, 0.35, txt=label, sz=14, col="ink", b=True, world=True))
        labels.append(O(f"value_{ci}", "text", 11.55, y, 1.05, 0.35, txt=f"{value:,}".replace(",", " "),
                        sz=14, col="ink", b=True, al="r", world=True))
    # Distinct starting geometry encodes the selected motion grammar while keeping
    # every data mark paired by stable identity. The second state is the chart's final.
    start_marks = []
    for o in marks:
        if motion == "match":
            dx, dy = -0.22, 0.0
        elif motion == "rise":
            dx, dy = 0.0, 0.72
        elif motion == "orbit":
            dx, dy = (o.y % 0.34) - 0.17, (o.x % 0.42) - 0.21
        elif motion == "camera":
            dx, dy = (o.x - SLIDE_W / 2) * -0.10, (o.y - SLIDE_H / 2) * -0.10
        else:  # flow: gather marks upstream, then move them along the measure.
            dx, dy = -0.65, (o.y % 0.26) - 0.13
        start_marks.append(o.copy(x=o.x + dx, y=o.y + dy))
    stage_a = Slide([*anchors, *start_marks, *labels,
                     O("chart_title", "text", 0.75, 0.65, 11.8, 0.55,
                       txt="ТЕМАТИЧЕСКИЙ ГРАФИК · исходное состояние", sz=22, col="ink", b=True, world=True),
                     O("total", "text", 0.75, 6.72, 11.8, 0.3,
                       txt=f"Итого: {total:,} · 1 отметка = до {unit_scale} единиц; значения точны".replace(",", " "),
                       sz=13, col="ink2", world=True)], bg="bg", cam=cam, dur=850, hold=1.5,
                    layout=f"thematic-{layout}", technique=f"thematic-{motion}", title=f"{motif_label} / {layout} / {motion}")
    stage_b = Slide([*anchors, *marks, *labels,
                     O("chart_title", "text", 0.75, 0.65, 11.8, 0.55,
                       txt="ТЕМАТИЧЕСКИЙ ГРАФИК · данные", sz=22, col="ink", b=True, world=True),
                     O("total", "text", 0.75, 6.72, 11.8, 0.3,
                       txt=f"Итого: {total:,} · 1 отметка = до {unit_scale} единиц; значения точны".replace(",", " "),
                       sz=13, col="ink2", world=True)], bg="bg", cam=cam, dur=850, hold=4.0,
                    layout=f"thematic-{layout}", technique=f"thematic-{motion}", title=f"{motif_label} / {layout} / {motion}")
    # Explicitly different transition pacing preserves a readable cinematic beat;
    # all marks are paired and remain fully editable in PowerPoint.
    if motion == "camera":
        stage_b.dur = 1250
    elif motion in ("orbit", "flow"):
        stage_b.dur = 1050
    return [stage_a, stage_b]


def state_fingerprint(slides: Sequence[Slide]) -> str:
    """Hash visible geometry and timeline; ignores IDs, colors, labels and random seeds."""
    states = []
    for slide in slides:
        objects = []
        for o in resolve(slide):
            geometry = o.meta.get("vec") if o.kind == "vec" else None
            objects.append((o.kind, round(o.x, 4), round(o.y, 4), round(o.w, 4), round(o.h, 4),
                            round(o.rot, 3), round(o.lw, 3), round(o.fa, 3), round(o.la, 3), o.dash, o.z,
                            json.dumps(geometry, sort_keys=True, separators=(",", ":")) if geometry else None))
        states.append((tuple(objects), slide.transition, slide.dur, round(slide.hold, 3), slide.mode))
    blob = json.dumps(states, separators=(",", ":"), ensure_ascii=True).encode()
    return hashlib.sha256(blob).hexdigest()


__all__ = ["MOTIFS", "LAYOUTS", "MOTIONS", "TREATMENTS", "FRAMINGS", "MAX_MARKS",
           "MIN_MARK_LABEL_PT", "combination_count", "iter_variants", "make_chart", "state_fingerprint"]
