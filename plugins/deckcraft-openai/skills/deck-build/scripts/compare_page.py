"""Страница сравнения вариантов презентации A/B/C: одни и те же моменты (GIF) столбцами, узор переходов, миниатюры,
выбор «лучший целиком» или «собрать из частей»; решение сохраняется в просмотре Codex или выгружается в JSON.

    python compare_page.py OUT_DIR VAR_DIR [VAR_DIR ...] --topic "..." --brief-url file:///path/to/brief/index.html
        [--lang ru|en] [--alt-topic "тема на втором языке"]
    python compare_page.py --apply-choice COMPARE_DIR CHOICE.json FINAL.pptx

Сравнение строится только из вариантов, собранных по сохранённому выбору опроса (/deck-brief): тема и ссылка на
опрос показываются в шапке страницы.

VAR_DIR — папка варианта со сборкой: report.json (variant, slides, lint/motion/xsd, gifs, pattern) и sheet.png
(так пишет examples/demo_deck.py с --gifs; свой генератор презентации пишет то же). Выход: OUT_DIR/index.html и
OUT_DIR/publish.json (карта файлов сравнения).
"""

from __future__ import annotations

from hashlib import sha256
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "pptx-morph" / "scripts"))

from morphkit.catalog import MOTIFS, NAVIGATION  # noqa: E402
from morphkit.combine import ACCENTS  # noqa: E402
from morphkit.palette import CATALOG  # noqa: E402
from morphkit.i18n import set_lang, tr  # noqa: E402

MOMENTS = [("layers", "Вход в раздел"), ("attention", "Кульминация"), ("finale", "Финал")]


def _copy_evidence(report, source, output, label, files):
    def resolve_asset(name):
        asset = (source / name).resolve()
        if not asset.is_relative_to(source.resolve()) or not asset.is_file():
            raise ValueError(f"Недоступный файл сравнения: {name}")
        return asset

    def copy(asset):
        dest = f"{label}/{asset.name}"
        (output / label).mkdir(parents=True, exist_ok=True)
        shutil.copy(asset, output / dest)
        files[dest] = str((output / dest).resolve())
        return dest

    times = [ms for ms, _ in report["frames"]]
    if not times or times != sorted(set(times)) or times[0] != 0:
        raise ValueError("Шкала кадров начинается с нуля и строго возрастает")
    artifact = resolve_asset(report["artifact"])
    digest = sha256(artifact.read_bytes()).hexdigest()
    if digest != report["sha256"]:
        raise ValueError("Сборка изменилась после подготовки кадров")
    frames = [(ms, resolve_asset(name)) for ms, name in report["frames"]]
    return {"scene": report["scene"], "title": report["title"], "method": report["method"],
            "artifact": copy(artifact), "sha256": digest,
            "frames": [[ms, copy(asset)] for ms, asset in frames]}


def _title(choices, key, lang) -> str:
    return tr(next((c.title for c in choices if c.key == key), key or "—"), lang)


def _titles(v: dict, lang: str) -> dict:
    """Подписи осей варианта на языке lang (страница переключает языки без пересборки)."""
    acc = (v.get("transition") or {}).get("accents") or []
    accents = ", ".join(tr(ACCENTS.get(a, (a,))[0], lang) for a in acc)
    return {"palette_title": tr(next((p.title for p in CATALOG if p.theme.name == v.get("palette")), v.get("palette")), lang),
            "navigation_title": _title(NAVIGATION, v.get("navigation"), lang),
            "motif_title": _title(MOTIFS, v.get("motif"), lang),
            "accents_title": accents,
            "transition_title": accents or tr("только Morph", lang)}


def build(out: Path, var_dirs: list[Path], topic: str = "", brief_url: str = "", lang: str = "ru",
          alt_topic: str = "") -> dict:
    """lang — язык, который страница показывает первым; второй доступен переключателем RU/EN.
    alt_topic — тема на втором языке (без неё в обоих языках тема как написал пользователь)."""
    lang = "en" if str(lang).lower().startswith("en") else "ru"
    set_lang(lang)
    out.mkdir(parents=True, exist_ok=True)
    common, files = [], {}
    for d in var_dirs:
        r = json.loads((d / "report.json").read_text(encoding="utf-8"))
        v = r["variant"]
        lab = v["label"]
        gifs = {}
        for k, rel in (r.get("gifs") or {}).items():
            dst = f"{lab}/{Path(rel).name}"
            (out / lab).mkdir(exist_ok=True)
            shutil.copy(d / rel, out / dst)
            gifs[k] = dst
            files[dst] = str((out / dst).resolve())
        sheet = None
        if (d / "sheet.png").exists():
            sheet = f"{lab}/sheet.png"
            (out / lab).mkdir(exist_ok=True)
            shutil.copy(d / "sheet.png", out / sheet)
            files[sheet] = str((out / sheet).resolve())
        evidence = _copy_evidence(r["evidence"], d, out, lab, files) if r.get("evidence") else None
        common.append({"label": lab, "variant": v, "slides": r["slides"], "gifs": gifs, "sheet": sheet,
                       "pattern": r.get("pattern") or [],
                       "qa": {"lint": r["lint_errors"], "motion": r["motion_lint"], "xsd": r["xsd"]}})
        if evidence:
            common[-1]["evidence"] = evidence
    shown = [v["evidence"] for v in common if v.get("evidence")]
    if shown and (len(shown) != len(common) or any(
            (e["scene"], [ms for ms, _ in e["frames"]]) !=
            (shown[0]["scene"], [ms for ms, _ in shown[0]["frames"]]) for e in shown)):
        raise ValueError("Для синхронного сравнения нужны одинаковые сцена и отметки времени")
    scope = {
        "topics": sorted((topic, alt_topic)),
        "brief_url": brief_url,
        "variants": common,
        "assets": {name: sha256(Path(path).read_bytes()).hexdigest() for name, path in files.items()},
    }
    review_id = sha256(json.dumps(scope, sort_keys=True).encode()).hexdigest()[:24]
    pack = {"lang": lang, "review_id": review_id}
    for lg in ("ru", "en"):
        pack[lg] = {"topic": topic if lg == lang or not alt_topic else alt_topic, "brief_url": brief_url, "lang": lg,
                    "variants": [{**c, **_titles(c["variant"], lg),
                                  **({"transition_title": c["evidence"]["method"]} if c.get("evidence") else {})}
                                 for c in common],
                    "moments": [(k, tr(t, lg)) for k, t in MOMENTS]}
    ui_en = json.loads((HERE.parents[1] / "pptx-morph" / "scripts" / "morphkit" / "data" / "ui_en.json").read_text(encoding="utf-8"))
    html = (HERE / "compare_page.html").read_text(encoding="utf-8").replace(
        "/*DATA*/null", json.dumps(pack, ensure_ascii=False).replace("</", "<\\/")).replace(
        "/*UI_EN*/{}", json.dumps(ui_en, ensure_ascii=False).replace("</", "<\\/"))
    (out / "index.html").write_text(html, encoding="utf-8")
    manifest = {"page": str((out / "index.html").resolve()), "files": files,
                "size_mb": round(sum(Path(p).stat().st_size for p in files.values()) / 2**20, 1)}
    if shown:
        manifest["review"] = {"id": review_id, "variants": {v["label"]: v["evidence"] for v in common}}
    (out / "publish.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return manifest


def apply_choice(comparison: Path, choice_file: Path, output: Path) -> str:
    """Deliver the exact reviewed candidate. Mixed choices require a separate rebuild."""
    manifest = json.loads((comparison / "publish.json").read_text(encoding="utf-8"))
    choice = json.loads(choice_file.read_text(encoding="utf-8"))
    if not isinstance(choice, dict):
        raise ValueError("Ожидается JSON выбора сравнения")
    review = manifest.get("review") or {}
    if not review or choice.get("review_id") != review["id"]:
        raise ValueError("Выбор относится к другой версии сравнения")
    label = choice.get("best")
    evidence = review["variants"].get(label) if isinstance(label, str) else None
    axes = choice.get("from")
    if not evidence or not isinstance(axes, dict) or axes.get("transition") != label or any(
            value != label for value in axes.values()):
        raise ValueError("Смешанный выбор требует новой сборки и предпросмотра")
    if choice.get("scene") != evidence["scene"] or choice.get("artifact_sha256") != evidence["sha256"]:
        raise ValueError("Сцена или файл изменились после выбора")
    source = (comparison / evidence["artifact"]).resolve()
    if not source.is_relative_to(comparison.resolve()) or source.suffix.lower() != ".pptx":
        raise ValueError("Ожидается файл PPTX из папки сравнения")
    data = source.read_bytes()
    digest = sha256(data).hexdigest()
    if digest != evidence["sha256"]:
        raise ValueError("Файл варианта изменился после предпросмотра")
    if output.suffix.lower() != ".pptx":
        raise ValueError("У итогового файла должно быть расширение .pptx")
    with output.open("xb") as stream:
        stream.write(data)
    return digest


def main() -> None:
    args = [a for a in sys.argv[1:]]
    if len(args) == 4 and args[0] == "--apply-choice":
        comparison, choice, output = map(Path, args[1:])
        digest = apply_choice(comparison, choice, output)
        print(json.dumps({"output": str(output), "sha256": digest}, ensure_ascii=False))
        return
    opts = {}
    for flag in ("--topic", "--brief-url", "--lang", "--alt-topic"):
        if flag in args:
            i = args.index(flag)
            opts[flag] = args[i + 1]
            del args[i:i + 2]
    m = build(Path(args[0]), [Path(a) for a in args[1:]], opts.get("--topic", ""), opts.get("--brief-url", ""),
              opts.get("--lang", "ru"), opts.get("--alt-topic", ""))
    print(json.dumps({"page": m["page"], "n_files": len(m["files"]), "size_mb": m["size_mb"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
