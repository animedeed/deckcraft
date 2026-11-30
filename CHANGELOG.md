# 0.3.11 — Show setup guidance in the first brief

- Show tool advice in the first brief even when the user only wants planning.
- Add a setup starter to the plugin card.

# 0.3.10 — Deckcraft setup and companion tools

- Add a setup skill in both OpenAI manifests and first-use guidance for briefs and builds.
- Document companion tools and link to installation instructions. Setup recommends missing tools for the task.

# 0.3.9 — Editable material realism

- Add bilingual guidance for constructing lifelike slide objects with light, contact shadows and editable material layers.
- Route realistic-object briefs and builds to the recipe, including separate HTML and PowerPoint render checks.

# 0.3.8 — Material and route motion

- Teach brief and build skills to plan material detail, depth and live motion for arbitrary themes.
- Add a finite liquid accent, grouped anchored sway, and an editable single-pass marker driven by a shared path.

# 0.3.6 — ChatGPT GitHub import and motion review

- Document workspace GitHub import separately from verified public-directory publication.
- Require semantic object pairing and intermediate-frame checks for combined animated decks.

# 0.3.5 — Keep readable demo navigation

- Widen the demo menu for Linux font metrics while keeping its 12 pt minimum.

# 0.3.4 — Portable demo navigation

- Fit the longest Russian demo menu label with Linux font metrics, preserving layout checks.

# 0.3.3 — Codex / ChatGPT Work portable package

- Add the separate OpenAI package and `.agents/plugins/marketplace.json` for installation from GitHub.
- Keep the original Claude package and its lifecycle/update behavior unchanged.
- Replace host-specific artifact storage with local JSON exchange for visual briefs and comparisons.
- Add toolbar selection for HTML presentations; preserve notes, overview, annotations, pointer, PDF and navigation.
- Add explicit optional OOXML/LibreOffice paths, UTF-8 page IO and a native PowerPoint static renderer.
- Add portable runtime diagnostics and Linux package/browser checks. Support hosted or local Python execution;
  document separate ChatGPT account installation/review and unverified web/mobile availability.

# Changelog

## 0.3.0 — 2026-10-27
- **Web presentations**: the same `Slide`/`O` build into one self-contained HTML file (`morphkit.html.export_html`)
  with real Morph by `!!` names (outlines with different point counts are resampled and aligned), clickable objects
  (`link`: slide, section, back, set, toggle), object states that spring between variants (`alt`, `when`),
  click steps, autoState, and the `.pptx` twin from the same slides (`for_pptx`).
- Modules: **fx.js** — 81 effects (38 entrances, 20 emphases, 23 exits, per-letter, typing, counters, text and number
  morph); **draw.js / morphkit.draw** — 20 hand-drawn elements in 5 styles (arrows, dimensions, braces, circles,
  stamps, stickers, title block, gauges, clocks, handwriting, flowcharts); **scenes.js / morphkit.scenes** — 18 live
  scenes (liquid in a glass, pouring stream, particles up to 6000 at 60 fps, signal through a network, gauge,
  terminal, confetti …); **sheets.js** — 19 sheet transitions; **ui.js** — menu (top / tabs / title block), overview,
  presenter view with timer and sync, pen, laser pointer, help, print to PDF, RU/EN interface.
- `/deck-brief` asks for the format (PowerPoint / HTML / both); `/deck-build` builds and checks the HTML
  (Playwright snapshots, 0 console errors, `morphkit.variety` monotony report).
- `examples/demo_web.py` — the demo presentation as an interactive HTML file (RU/EN).
- Draw module: stamps and handwriting pass lint in the `.pptx` twin; `multiply` inks switch to `screen` on dark slides.
- Docs: `references/web.md`, module contract `scripts/morphkit/web/CONTRACT.md` (+ Russian originals); update
  instructions for Claude Cowork.

## 0.2.1 — 2026-10-13
- RU/EN switch translates the user's topic, sections and audience too (the brief stores them in both languages:
  `brief_page.py --alt-topic --alt-sections --alt-audience`, `compare_page.py --alt-topic`); topic words in the
  reasons come from the translated text. The choice is kept by the original section names.
- README: the English survey screenshot shows an English page.

## 0.2.0 — 2026-10-13
- Survey: pick several palettes, motifs, navigation systems, accent transitions and motion languages per section
  (the number on a card is its priority); the plan of presentation variants A/B/C is shown live. Every item has a GIF
  preview; the section rows switch their GIF as you pick a motion language.
- `morphkit.combine`: most-different variant combos; accent transitions are a system — one type on every section
  boundary or none, the finale accent only at the end; Morph stays the main transition.
- Compare page (only after the variants are built from the saved survey choice): the same moments of every variant
  side by side, images open full size; pick the best or assemble the result from parts.
- English: the whole plugin works in `en` or `ru` — catalog, palettes, GIF captions, demo presentation (with its own
  English sentence), survey and compare pages with an RU/EN switch; skill docs are in English (Russian originals
  are kept as `*.ru.md`).
- Smoother shapes: Hermite smoothing of custom outlines, no gaps between petals and layers; resampling keeps corners.
- Navigation previews (counter, menu, agenda, pointer) and native-transition previews in the survey.
- Update check at session start: "deckcraft X is available — update now / later / skip"
  (off with `DECKCRAFT_NO_UPDATE_CHECK=1`).

## 0.1.1 — 2026-10-13
- Lab examples use illustrative numbers; your own data can be passed via `DECKCRAFT_LAB_DATA` (JSON).
- Text measurement finds metric-compatible fonts on macOS and Windows; XSD and LibreOffice checks are skipped with a hint when missing.

## 0.1.0 — 2026-10-13
- `/deck-brief`: text → structure, short survey; "trust me" mode (auto brief + storyboard) or "customize" mode
  (published survey page with GIF previews, choice saved for Claude to read).
- `/deck-build`: build with morphkit and full QA (lint, motion lint, XSD, LibreOffice effects check, render, GIFs).
- `/deck-remix`: edit an existing .pptx keeping what works (`morphkit.existing.Deck`).
- `/deck-review`: design critique with a severity table and motion sketches of any deck (`Deck.to_slides()`).
- Skills `pptx-morph` (engine, 54 Morph techniques, motif roles, process grammar, 12 palettes, ~300-variant form lab)
  and `pptx-design` (composition, rhythm, deck structure).
- Demo deck built from scratch: `plugins/deckcraft/skills/pptx-morph/scripts/examples/demo_deck.py`.
