"""Read-only dependency diagnostics for a local Deckcraft executor."""
from __future__ import annotations

import importlib
import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys

REQUIRED = {"python-pptx": "pptx", "lxml": "lxml", "Pillow": "PIL", "numpy": "numpy", "shapely": "shapely"}


def _find_executable(env_name: str, names: tuple[str, ...], candidates: tuple[Path, ...] = ()) -> tuple[str | None, str | None]:
    """Return an available executable and how it was found; never installs or launches it."""
    configured = os.environ.get(env_name)
    if configured:
        if Path(configured).is_file():
            return configured, "configured"
    for name in names:
        found = shutil.which(name)
        if found:
            return found, "path"
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate), "standard"
    return None, None


def _windows_candidates(product: str) -> tuple[Path, ...]:
    """Known per-user and Office install locations; empty on non-Windows hosts."""
    if sys.platform != "win32":
        return ()
    roots = [Path(os.environ.get(key, default)) for key, default in (
        ("PROGRAMFILES", r"C:\Program Files"),
        ("PROGRAMFILES(X86)", r"C:\Program Files (x86)"),
    )]
    if product == "powerpoint":
        return tuple(root / suffix / "POWERPNT.EXE" for root in roots for suffix in (
            "Microsoft Office/root/Office16", "Microsoft Office/Office16", "Microsoft Office/Office15"))
    if product == "browser":
        local = Path(os.environ["LOCALAPPDATA"]) if os.environ.get("LOCALAPPDATA") else None
        local_candidates = ((local / "Google/Chrome/Application/chrome.exe",
                             local / "Microsoft/Edge/Application/msedge.exe") if local else ())
        return (*local_candidates,
                *(root / "Google/Chrome/Application/chrome.exe" for root in roots),
                *(root / "Microsoft/Edge/Application/msedge.exe" for root in roots))
    return ()


def _playwright_browsers() -> tuple[Path, ...]:
    """Inspect conventional Playwright browser caches without invoking Playwright."""
    configured = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    if configured and configured != "0":
        roots = [Path(configured)]
    elif sys.platform == "win32":
        roots = [Path(os.environ["LOCALAPPDATA"]) / "ms-playwright"] if os.environ.get("LOCALAPPDATA") else []
    else:
        cache = os.environ.get("XDG_CACHE_HOME")
        profile = os.environ.get("HOME")
        roots = [Path(cache) / "ms-playwright"] if cache else ([Path(profile) / ".cache/ms-playwright"] if profile else [])
    layouts = ("chromium-*/chrome-win/chrome.exe", "chromium-*/chrome-linux/chrome",
               "chromium-*/chrome-linux64/chrome", "chromium-*/chrome-mac/Chromium.app/Contents/MacOS/Chromium")
    found = []
    for root in roots:
        for layout in layouts:
            found.extend(path for path in root.glob(layout) if path.is_file())
    return tuple(sorted(found))


def inspect() -> dict:
    packages = {}
    for distribution, module in REQUIRED.items():
        try:
            importlib.import_module(module)
            packages[distribution] = {"ok": True, "version": importlib.metadata.version(distribution)}
        except (ImportError, OSError) as exc:
            packages[distribution] = {"ok": False, "error": str(exc)}
    schema_dir = os.environ.get("DECKCRAFT_XSD_DIR")
    schema = Path(schema_dir) / "pml.xsd" if schema_dir else None
    browser, browser_source = _find_executable(
        "DECKCRAFT_CHROME", ("chrome", "chrome.exe", "google-chrome", "chromium", "chromium-browser", "msedge", "msedge.exe"),
        _windows_candidates("browser"))
    if not browser:
        cached_browsers = _playwright_browsers()
        if cached_browsers:
            browser, browser_source = str(cached_browsers[0]), "playwright-cache"
    powerpoint, powerpoint_source = _find_executable(
        "DECKCRAFT_POWERPOINT", ("POWERPNT.EXE", "powerpnt"), _windows_candidates("powerpoint"))
    try:
        playwright_installed = importlib.util.find_spec("playwright") is not None
    except (ImportError, ValueError):
        playwright_installed = False
    optional = {"soffice": os.environ.get("DECKCRAFT_SOFFICE") or shutil.which("soffice"),
                "pdftoppm": os.environ.get("DECKCRAFT_PDFTOPPM") or shutil.which("pdftoppm"),
                "playwright": playwright_installed,
                "browser": browser,
                "browser_source": browser_source,
                "powerpoint": powerpoint,
                "powerpoint_source": powerpoint_source,
                "xsd": "available" if schema and schema.is_file() else "invalid path" if schema else "not configured"}
    ok = sys.version_info >= (3, 10) and all(item["ok"] for item in packages.values())
    return {"ok": ok, "python": sys.executable, "python_version": sys.version.split()[0],
            "packages": packages, "optional": optional,
            "next_step": None if ok else "Use a compatible Python 3.10+ virtual environment and install requirements.txt there."}


if __name__ == "__main__":
    report = inspect()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(0 if report["ok"] else 1)
