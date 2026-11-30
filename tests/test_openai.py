"""Run with python tests/test_openai.py; add --browser for local browser/PDF checks."""
from __future__ import annotations

import base64
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/deckcraft-openai"
ENGINE = PLUGIN / "skills/pptx-morph/scripts"
sys.path.insert(0, str(ENGINE))
from morphkit import O, Slide, build_pptx
from morphkit import qa
from morphkit.html import export_html
from morphkit.catalog import auto_brief
from morphkit.combine import plan_variants
from morphkit.palette import CATALOG
from morphkit.recipes import travelling_marker
from morphkit.scenes import liquid
from pptx import Presentation

BROWSER = "--browser" in sys.argv
if BROWSER:
    sys.argv.remove("--browser")


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class OpenAIPackage(unittest.TestCase):
    def test_environment_check_reports_browser_playwright_and_powerpoint_separately(self):
        checker = load_module("deckcraft_check_environment", PLUGIN / "scripts/check_environment.py")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            chrome = root / "chrome.exe"
            powerpoint = root / "POWERPNT.EXE"
            chrome.touch()
            powerpoint.touch()
            with patch.dict(os.environ, {"DECKCRAFT_CHROME": str(chrome),
                                         "PROGRAMFILES": str(root),
                                         "PROGRAMFILES(X86)": str(root / "x86"),
                                         "LOCALAPPDATA": str(root / "local")}, clear=True), \
                    patch.object(checker.sys, "platform", "win32"), \
                    patch.object(checker.importlib.util, "find_spec", return_value=object()), \
                    patch.object(checker.shutil, "which", side_effect=lambda name: str(powerpoint) if name == "POWERPNT.EXE" else None):
                report = checker.inspect()
            self.assertTrue(report["optional"]["playwright"])
            self.assertEqual(report["optional"]["browser"], str(chrome))
            self.assertEqual(report["optional"]["browser_source"], "configured")
            self.assertEqual(report["optional"]["powerpoint"], str(powerpoint))
            self.assertEqual(report["optional"]["powerpoint_source"], "path")
            cached = root / "pw-cache/chromium-1234/chrome-win/chrome.exe"
            cached.parent.mkdir(parents=True)
            cached.touch()
            with patch.dict(os.environ, {"PLAYWRIGHT_BROWSERS_PATH": str(root / "pw-cache"),
                                         "PROGRAMFILES": str(root), "PROGRAMFILES(X86)": str(root / "x86")}, clear=True), \
                    patch.object(checker.sys, "platform", "win32"), \
                    patch.object(checker.importlib.util, "find_spec", return_value=None), \
                    patch.object(checker.shutil, "which", return_value=None):
                cached_report = checker.inspect()
            self.assertFalse(cached_report["optional"]["playwright"])
            self.assertEqual(cached_report["optional"]["browser"], str(cached))
            self.assertEqual(cached_report["optional"]["browser_source"], "playwright-cache")

    def test_finite_material_motion_transfers_to_editable_route(self):
        # A laboratory conveyor is independent of the wine and grid showcase scenes.
        path = [(6.2, 3.1), (7.8, 3.1), (8.0, 3.9)]
        dot, effects = travelling_marker("box-marker", path, color="accent", seconds=1.8)
        self.assertEqual(effects[1].path, path)
        self.assertFalse(effects[1].repeat)
        self.assertEqual(liquid("tank", motion_for=3.45)["motion_for"], 3.45)
        self.assertNotIn("motion_for", liquid("tank"))
        with self.assertRaises(ValueError):
            liquid("tank", motion_for=-1)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            deck = [Slide([dot], fx=effects)]
            theme = CATALOG[0].theme
            html, pptx = root / "transport.html", root / "transport.pptx"
            export_html(deck, theme, html)
            build_pptx(deck, theme, pptx)
            self.assertIn('"path":[[6.2,3.1],[7.8,3.1],[8.0,3.9]]', html.read_text(encoding="utf-8"))
            with ZipFile(pptx) as archive:
                self.assertIn(b"<p:animMotion", archive.read("ppt/slides/slide1.xml"))
            self.assertEqual(Presentation(pptx).slides[0].shapes[0].name, "box-marker")

    def test_variant_count_respects_available_distinct_choices(self):
        self.assertEqual([v["label"] for v in plan_variants({"variants": 500})], ["A"])
        choice = {"palettes": ["ink", "ink"], "sections": {"Документы": ["camera", "fade"]}, "variants": 3}
        self.assertEqual([v["label"] for v in plan_variants(choice)], ["A", "B"])
        self.assertEqual(plan_variants({"variants": "old-format"})[0]["label"], "A")
        choice["palettes"] = ["ink", "neuro"]
        variants = plan_variants(choice)
        self.assertEqual([v["label"] for v in variants], ["A", "B", "C"])
        self.assertEqual(len({(v["palette"], tuple(v["sections"]["Документы"])) for v in variants}), 3)

    def test_font_selection_rejects_incomplete_cyrillic_substitute(self):
        with tempfile.TemporaryDirectory() as directory:
            bad, good = [str(Path(directory) / name) for name in ("bad.woff2", "good.ttf")]
            for path in (bad, good):
                Path(path).touch()
            with patch.object(qa, "_fontconfig_path", return_value=bad), \
                    patch.object(qa, "_alias_paths", return_value=(good,)), \
                    patch.object(qa, "_coverage_font", return_value=True), \
                    patch.object(qa, "_has_glyph", side_effect=lambda path, char: path == good or char == "К"):
                qa._find_font_file.cache_clear()
                try:
                    self.assertEqual(qa._find_font_file("unlisted", False, "Ки"), good)
                    self.assertEqual(qa._find_font_file("unlisted", False, "Ки✓"), good)
                finally:
                    qa._find_font_file.cache_clear()

    def test_comparison_evidence_rejects_changed_artifact(self):
        compare = load_module("compare", PLUGIN / "skills/deck-build/scripts/compare_page.py")
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory)
            artifact = source / "deck.pptx"
            artifact.write_bytes(b"original")
            (source / "frame.png").write_bytes(b"frame")
            record = {"scene": "proof", "title": "S1 to S2", "method": "simulation",
                      "artifact": artifact.name, "sha256": compare.sha256(artifact.read_bytes()).hexdigest(),
                      "frames": [[0, "frame.png"]]}
            result = compare._copy_evidence(record, source, source / "out", "A", {})
            self.assertEqual(result["sha256"], record["sha256"])
            artifact.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "Сборка изменилась"):
                compare._copy_evidence(record, source, source / "out", "A", {})
            self.assertEqual((source / "out" / result["artifact"]).read_bytes(), b"original")

    def test_package_has_no_desktop_requirement(self):
        for relative in ('plugin.json', '.codex-plugin/plugin.json'):
            manifest = json.loads((PLUGIN / relative).read_text(encoding='utf-8'))
            extension = manifest.get('extensions', {}).get('com.openai', manifest)
            self.assertIs(extension['requires_local_executor'], False)
            self.assertEqual(extension['hooks'], [])
        self.assertFalse((PLUGIN / 'mcp.json').exists())
        for skill in (PLUGIN / 'skills').glob('*/SKILL.md'):
            self.assertTrue(skill.read_text(encoding='utf-8').startswith('---\n'))

    def test_missing_and_invalid_optional_tools_are_distinct(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            with patch.dict(os.environ, {}, clear=True):
                qa._schema_dir.cache_clear()
                self.assertFalse(qa.xsd_available())
                with self.assertRaises(FileNotFoundError):
                    qa.xsd_check(path / "missing.pptx", required=True)
            with patch.dict(os.environ, {"DECKCRAFT_XSD_DIR": str(path)}):
                qa._schema_dir.cache_clear()
                with self.assertRaises(FileNotFoundError):
                    qa.xsd_available()
            fake = path / "soffice.exe"
            fake.touch()
            with patch.dict(os.environ, {"DECKCRAFT_SOFFICE": str(fake)}):
                self.assertEqual(qa._soffice(), [str(fake)])
            with patch.dict(os.environ, {"DECKCRAFT_SOFFICE": str(path / "absent.exe")}):
                with self.assertRaises(FileNotFoundError):
                    qa._soffice()
        qa._schema_dir.cache_clear()

    def test_shared_scenes_preserve_editable_content_and_notes(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            theme = CATALOG[0].theme
            slides = [Slide([O("title", "text", 1, 1, 10, 1, txt=f"Deckcraft {i}", sz=30)],
                            title=f"Slide {i}", notes=f"Speaker note {i}") for i in (1, 2)]
            result = build_pptx(slides, theme, out / "deck.pptx")
            export_html(slides, theme, out / "deck.html", lang="en")
            prs = Presentation(result["path"])
            self.assertEqual(len(prs.slides), 2)
            for i, slide in enumerate(prs.slides, 1):
                self.assertTrue(any(shape.has_text_frame and shape.text == f"Deckcraft {i}" for shape in slide.shapes))
                self.assertIn(f"Speaker note {i}", slide.notes_slide.notes_text_frame.text)
            self.assertIn("Speaker note 2", (out / "deck.html").read_text(encoding="utf-8"))

    @unittest.skipUnless(BROWSER, "add --browser to exercise the comparison widget")
    def test_compare_choice_widget_and_json_fallback(self):
        from playwright.sync_api import sync_playwright

        compare = load_module("deckcraft_compare", PLUGIN / "skills/deck-build/scripts/compare_page.py")
        with tempfile.TemporaryDirectory() as directory, sync_playwright() as playwright:
            out = Path(directory)
            variants = []
            for label in ("A", "B"):
                variant = out / label
                variant.mkdir()
                report = {"variant": {"label": label, "palette": CATALOG[0].theme.name,
                                      "motif": "bunch", "navigation": "menu"},
                          "slides": 2, "lint_errors": 0, "motion_lint": 0, "xsd": "skipped"}
                (variant / "report.json").write_text(json.dumps(report), encoding="utf-8")
                variants.append(variant)
            manifest = compare.build(out / "compare", variants, "Data model", lang="en")
            launch = {"executable_path": os.environ["DECKCRAFT_CHROME"]} if os.environ.get("DECKCRAFT_CHROME") else {}
            browser = playwright.chromium.launch(**launch)
            page = browser.new_page(accept_downloads=True)
            url = "https://deckcraft.test/compare"
            page.route(url, lambda route: route.fulfill(path=manifest["page"], content_type="text/html; charset=utf-8"))
            page.add_init_script("""
                window.openai = {setWidgetState: async data => {
                    if (window.rejectSave) throw new Error("Unavailable");
                    window.savedChoice = data.modelContent.deckcraftCompareChoice;
                }};
            """)
            page.goto(url)
            page.locator("#best").get_by_role("button", name="B").click()
            page.locator("#notes").fill("Stage the labels")
            page.locator("#save").click()
            self.assertIn("saved in the preview", page.locator("#status").inner_text())
            saved = page.evaluate("window.savedChoice")
            self.assertEqual((saved["best"], saved["notes"]), ("B", "Stage the labels"))
            page.reload()
            self.assertEqual(page.locator("#notes").input_value(), "Stage the labels")
            page.evaluate("""saved => {
                const value = {...saved, review_id:"different", notes:"Wrong review"};
                window.dispatchEvent(new CustomEvent("openai:set_globals",
                    {detail:{globals:{widgetState:{modelContent:{deckcraftCompareChoice:value}}}}}));
            }""", saved)
            self.assertEqual(page.locator("#notes").input_value(), "Stage the labels")
            page.evaluate("""saved => {
                const value = {...saved, notes:"From host"};
                window.dispatchEvent(new CustomEvent("openai:set_globals",
                    {detail:{globals:{widgetState:{modelContent:{deckcraftCompareChoice:value}}}}}));
            }""", saved)
            self.assertEqual(page.locator("#notes").input_value(), "From host")
            for control in ("#download-choice", "#save"):
                page.evaluate("window.rejectSave = true")
                with page.expect_download() as downloaded:
                    page.locator(control).click()
                copy = json.loads(Path(downloaded.value.path()).read_text())
                self.assertEqual((copy["best"], copy["review_id"]), ("B", saved["review_id"]))
            browser.close()

    @unittest.skipUnless(BROWSER, "add --browser to exercise JSON downloads and UI")
    def test_visual_choice_roundtrip_and_html_controls(self):
        from playwright.sync_api import sync_playwright
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            assets = out / "brief"
            assets.mkdir()
            # A tiny static fixture is sufficient: this checks state exchange, not preview artwork.
            (assets / "pixel.png").write_bytes(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a6ioAAAAASUVORK5CYII="))
            index = {"gifs": {}, "palettes": [{"key": p.theme.name, "title": p.title, "why": p.why, "dark": p.dark, "png": "pixel.png"} for p in CATALOG]}
            (assets / "index.json").write_text(json.dumps(index), encoding="utf-8")
            brief = auto_brief("Data model", ["Data", "Result"], "colleagues", 10, lang="en")
            brief_page = load_module("deckcraft_brief", PLUGIN / "skills/deck-brief/scripts/brief_page.py")
            brief_page.build(assets, brief, "en")
            compare_page = load_module("deckcraft_compare", PLUGIN / "skills/deck-build/scripts/compare_page.py")
            variants = []
            for label in ("A", "B"):
                d = out / label
                d.mkdir()
                report = {"variant": {"label": label, "palette": CATALOG[0].theme.name, "motif": "bunch", "navigation": "menu"},
                          "slides": 2, "lint_errors": 0, "motion_lint": 0, "xsd": "skipped", "gifs": {}}
                (d / "report.json").write_text(json.dumps(report), encoding="utf-8")
                variants.append(d)
            compare_page.build(out / "compare", variants, topic="Data model", lang="en")
            legacy_scope = {
                "topics": ["", "Data model"], "brief_url": "", "assets": {},
                "variants": [{"label": label, "variant": {"label": label, "palette": CATALOG[0].theme.name,
                             "motif": "bunch", "navigation": "menu"}, "slides": 2, "gifs": {}, "sheet": None,
                             "pattern": [], "qa": {"lint": 0, "motion": 0, "xsd": "skipped"}}
                             for label in ("A", "B")],
            }
            legacy_id = sha256(json.dumps(legacy_scope, sort_keys=True).encode()).hexdigest()[:24]
            self.assertIn(legacy_id, (out / "compare/index.html").read_text(encoding="utf-8"))
            errors = []
            with sync_playwright() as p:
                launch = {"executable_path": os.environ["DECKCRAFT_CHROME"]} if os.environ.get("DECKCRAFT_CHROME") else {}
                browser = p.chromium.launch(**launch)
                page = browser.new_page(accept_downloads=True, viewport={"width": 1600, "height": 900})
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto((assets / "index.html").as_uri())
                page.wait_for_selector("#show-ui")
                default = json.loads(page.locator("#json").text_content())
                self.assertEqual(len(default["show_ui"]["toolbar"]), 9)
                page.locator("#nvar").get_by_role("button", name="3").click()
                self.assertEqual(page.locator("#plan .var").count(), 1)
                page.locator('#pal button.opt[aria-pressed="false"]').first.click()
                self.assertEqual(page.locator("#plan .var").count(), 2)
                page.evaluate("state.sections[Object.keys(state.sections)[0]] = ['fragments', 'dots']; summary()")
                self.assertEqual(page.locator("#plan .var").count(), 3)
                for key in ("pen", "laser", "presenter", "fullscreen", "help"):
                    page.locator(f'input[data-ui="{key}"]').uncheck()
                page.locator('input[data-ui="printNotes"]').check()
                page.locator("#show-ui-menu").select_option("tabs")
                with page.expect_download() as downloaded:
                    page.locator("#save").click()
                downloaded.value.save_as(out / "choice.json")
                choice = json.loads((out / "choice.json").read_text(encoding="utf-8"))
                self.assertEqual(choice["show_ui"]["toolbar"], ["navigation", "notes", "overview", "print"])
                page.reload()
                self.assertEqual(json.loads(page.locator("#json").text_content())["show_ui"], choice["show_ui"])
                for lang, title in (("ru", "Панель HTML-презентации"), ("en", "HTML presentation controls")):
                    page.locator(f'#langsw button[lang="{lang}"]').click()
                    self.assertEqual(page.locator("#show-ui h2").text_content(), title)
                page.goto((out / "compare/index.html").as_uri())
                page.locator("#notes").fill("Keep original artwork")
                with page.expect_download() as downloaded:
                    page.locator("#save").click()
                downloaded.value.save_as(out / "compare.json")
                self.assertEqual(json.loads((out / "compare.json").read_text(encoding="utf-8"))["notes"], "Keep original artwork")
                slides = [Slide([O("title", "text", 1, 1, 10, 1, txt=f"Slide {i}", sz=30)], notes=f"Note {i}") for i in (1, 2)]
                export_html(slides, CATALOG[0].theme, out / "custom.html", lang="en", ui=choice["show_ui"])
                page.goto((out / "custom.html").as_uri())
                page.wait_for_function("window.DC && DC.ui")
                labels = page.locator(".dcu-hud button").all_text_contents()
                self.assertIn("PDF", labels)
                self.assertNotIn("Pen", labels)
                page.evaluate("DC.ui.notes(true); DC.ui.overview(true)")
                self.assertTrue(page.locator(".dcu-notes").is_visible())
                self.assertTrue(page.locator(".dcu-ov").is_visible())
                page.evaluate("DC.ui.overview(false); DC.ui.printPrepare()")
                self.assertEqual(page.locator("#dcu-print .dcu-page").count(), 4)
                pdf = page.pdf(prefer_css_page_size=True, print_background=True)
                self.assertTrue(pdf.startswith(b"%PDF"))
                export_html(slides, CATALOG[0].theme, out / "full.html", lang="en")
                page.goto((out / "full.html").as_uri())
                page.wait_for_function("window.DC && DC.ui")
                for key, flag in (("d", "pen"), ("l", "laser")):
                    page.keyboard.press(key)
                    self.assertTrue(page.evaluate(f"DC.ui.state.{flag}"))
                    page.keyboard.press(key)
                with page.expect_popup() as popup:
                    page.keyboard.press("p")
                popup.value.wait_for_load_state()
                self.assertIn("presenter", popup.value.url)
                popup.value.close()
                browser.close()
            self.assertFalse(errors, errors)


if __name__ == "__main__":
    unittest.main()
