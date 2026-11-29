# Reviewing Deckcraft motion in Codex Cloud

Use two stages for decisions. The brief page shows candidate motifs and techniques. The comparison page shows GIFs rendered from actual variants and records the reviewer's decision. Send transition previews before asking the reviewer to download and open a PowerPoint file.

## Existing entry points

- `plugins/deckcraft-openai/scripts/check_environment.py` reports installed Python requirements and optional render tools.
- `skills/deck-brief/scripts/brief_page.py` assembles the brief.
- `skills/deck-build/scripts/compare_page.py` consumes variant reports with `variant`, `slides`, `gifs`, and QA fields. It writes a comparison page and an asset manifest. The comparison page exports the decision as JSON.
- `motion.render_transition()` and `motion.preview()` render motion for review. Include time before the main transition and a pause at the settled state when generating GIFs.

A compact conversation preview can use the same GIF assets with a selector and local choice state. Embed small review assets or preserve the original comparison manifest. Keep a separately accessible decision JSON if the chat client cannot pass the selected state back.

In a real review, the assistant received the selection from an embedded preview through `window.openai.setWidgetState` with a model-visible choice. The separately downloaded comparison JSON confirmed the same decision. Identify the comparison and the specific effect in the saved state so approval of one animation cannot be read as approval of another. A standalone HTML download provides the export path when the conversation bridge is unavailable.

## Reproduced limitations

| Issue | Evidence | Suggested acceptance test |
|---|---|---|
| Cyrillic text rendered as missing glyphs | In one Codex Cloud runtime, `fc-match Carlito` returned a substitute with identical glyph masks for different Cyrillic letters. Selecting installed Liberation Sans for preview measurements fixed the glyphs. | Test that the chosen font covers the input text before accepting a fontconfig substitution. Report the font used and whether metrics are approximate. |
| Imported images and motion previews | `Deck.to_slides()` substitutes image frames and does not restore the original effect timelines. In the current renderer, restoring the source of an `O(kind="img")` alone still does not display the picture. | A PPTX fixture with a cropped image must show the image at full opacity in a settled frame and with the correct crop and alpha during a transition. Report imported animation classes that cannot be reconstructed. |
| Transition names overstate continuity | Repeated static particles and footers can dominate the pair count. Unrelated business objects may also inherit the same names across scenes. | Report stationary background pairs separately. Test expected semantic pairs and forbidden matches, and label the result as an estimate of PowerPoint playback. |

## Validation levels

Keep XML schema checks, static render, native-effect import, and motion simulation distinct. Check real playback and what happens when a repeated effect is interrupted in PowerPoint. Never treat a GIF simulation as evidence that PowerPoint replayed the animation.

Environment used for this experiment: Python 3.12, existing PowerPoint/image/XML libraries, LibreOffice and Poppler, with Shapely 2.2.0 installed into an approved isolated temporary directory. Transitional schemas were supplied via `DECKCRAFT_XSD_DIR`. No plugin installation or lifecycle hook was involved.

The OpenAI comparison page saves a model-visible `deckcraftCompareChoice` when the host exposes `setWidgetState`. The choice belongs to the comparison identified by `review_id`, which is derived from its topic, variants, and preview assets. In the hosted view, JSON export is a separate action. For offline use or a failed host write, saving downloads the same JSON automatically. Browser storage restores choices across reloads when available.
