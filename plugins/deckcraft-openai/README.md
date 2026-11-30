# Deckcraft — Codex and ChatGPT Work

PowerPoint with Morph/native animations and interactive HTML from shared scenes. Includes visual briefs, configurable HTML toolbar, build/remix/review and content/motion checks.

For thematic count charts, use `python scripts/build_thematic.py spec.json OUTPUT_DIR`. The package exports both formats from shared scenes and supports a custom outline for a subject outside the catalogue. See [thematic chart guidance](skills/pptx-design/references/thematic-charts.md) and [русская инструкция](skills/pptx-design/references/thematic-charts.ru.md).

Uses a hosted or local Python code environment. Includes no desktop-only execution requirement. ChatGPT web/mobile requires Work, account installation and code execution; publishing on GitHub alone does not provide these. See [RUNTIME.md](RUNTIME.md) for runtime discovery, dependencies and checks. The public repository contains the separate original Claude package.

Install from the repository marketplace:

```text
codex plugin marketplace add animedeed/deckcraft --ref main
codex plugin add deckcraft@deckcraft
```

After installation use **Set up** where available, or ask Deckcraft to check its tools. The first brief or build can also offer relevant missing tools. See [Companion tools and installation links / Рекомендации по инструментам](TOOLS.md).
