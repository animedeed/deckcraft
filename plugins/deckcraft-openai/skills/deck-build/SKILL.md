---
name: deck-build
description: "Build and verify a PowerPoint with Morph/native animation, a standalone interactive HTML presentation, or both from an agreed Deckcraft brief. Uses the shared scene model, actual variant renders, and measured QA."
---

# Deckcraft build

If there is no agreed brief, use deck-brief first. Read the installed plugin's RUNTIME.md, ../pptx-morph/SKILL.md and ../pptx-design/references/structure.md. Paths in this skill are relative to the installed deck-build skill. Save source-derived work products in the task workspace, never in the plugin cache. Check the host runtime and actual available renderers before building. Do not install dependencies or modify the environment as a side effect.

If [Deckcraft setup](../deck-setup/SKILL.md) has not checked the current host in this chat, follow it before building. Continue when the build dependencies are ready, and offer optional verification tools only when relevant.

## 1. Validate the inputs

Read brief.json, deck_profile.json and the approved storyboard. Confirm that they refer to the same project, source version, output formats and choices. Read any survey or comparison choice as real file content or pasted JSON. Browser localStorage is not a file the model can read.

- For a brief survey choice, validate the supported schema, section names, catalog keys, priority order, notes, show_ui values and requested variant count. Preserve choices and notes when merging them into the brief.
- For a built-deck comparison, validate the comparison/review ID, labels and selectable axes against the active comparison package and reports. Reject stale IDs, unknown variants and malformed values. Never interpret one selected effect as approval of other transitions.
- If a choice is missing, identify the missing value and use the user's already stated preference where possible. Do not silently replace an invalid selection with an automatic recommendation.
- Preserve the requested design reference, content source, artwork and speaker division as separate source roles. Record what must remain. Do not invent factual claims or numbers.

When a variant is chosen or mixed, it becomes a new build input. Rebuild, run QA and generate a new comparison preview from that build. Bind the final comparison to the resulting file and changed scene. If the file or its relevant scene changes, mark the old preview stale and rebind it before asking for approval. A reproducible scene fingerprint can supplement the final file hash; neither substitutes for checking the final playback when that is available.

## 2. Generate from the shared scene model

Keep build_deck.py, brief.json, deck_profile.json and asset references in the task work folder. Resolve the installed ../pptx-morph/scripts directory explicitly and follow RUNTIME.md for Python. The same Slide/O scene data must drive the HTML and PowerPoint exports.

- Load the agreed theme from morphkit.palette.CATALOG and the profile with DeckProfile.load. Apply the language with morphkit.i18n.set_lang and localize. Pass text through fit_text. Only use sourced numbers.
- Use morphkit.motif for recurring roles and lab families for reusable forms and states. Copy appropriate shape functions into story scenes, not entire unrelated demo slides. Give persistent semantic objects stable names so Morph can connect them. Preserve the same document or data point across states when it represents the same thing.
- Select one navigation system. Keep a section's movement language recognizable. Use morphkit.combine.transition_pattern and motion_schedule according to their current signatures and the brief. Use native transition accents only when selected and purposeful.
- Use helpers according to the meaning: process.Carrier for a changing entity; ops.explode/gather for separation or assembly; Cam for framing and scale; recipes.flow_along for a signal along real connectors; document recipes for physical sheets; chart components or shapes for data. Verify a helper against its family implementation before relying on it.
- Record layout, technique, title and useful speaker notes on each slide. Notes explain what to say, why the visual changes and any handoff. The slide itself supports the spoken story rather than duplicating the entire script.
- Follow the agreed level of detail. Minimalism requires a reason in the brief; do not reduce rich source material to a sparse template. Keep topic-specific objects, texture and spatial context where they support the story, then retain clear pauses for data reading.
- For a live motif, implement the storyboarded opening pose, settled pose, origin, duration and still elements. In HTML use a fitting scene such as `liquid` or `signal`, with reduced-motion behavior. In PowerPoint represent the same semantic change with stable named editable objects across scene states and Morph or supported native effects. If continuous motion only exists in HTML, state the PowerPoint equivalent and its limitation.
- Use `recipes.travelling_marker` when both formats should follow the same drawn route once. Draw the conduit and construct the marker from the same coordinates. This works for a cable, conveyor, watercourse or a particle travelling through a chamber. Use `liquid(..., motion_for=3.5)` for a short HTML liquid accent with a settled frame. Pair it with editable surface and bubble shapes when PowerPoint needs an equivalent.

## 3. Build all requested outputs

For HTML, call morphkit.html.export_html with sections, the agreed brief.show_ui and language. Preserve the selected UI keys and include the HTML UI module. HTML remains a single self-contained file. Its print/PDF output is static. Do not claim that HTML-only live scenes or controls are native PowerPoint effects.

For PowerPoint, call build_pptx on the approved slide scene model. Preserve editable text and shapes, notes, stable names for intended Morph pairs and source artwork. When identical artwork recurs, use the same semantic name and geometry rule across states. Unrelated content should enter or exit independently. Do not prefix every object with a unique slide number.

For both formats, export from the same story scene model and compare the matching key states. Report any behavior that can only exist in one format.

## 4. Build candidate variants and comparison previews

For a thematic chart or a dense field of observations, read [Thematic charts and data motion](../pptx-design/references/thematic-charts.md). Use the shared `morphkit.thematic` recipe or build a custom mark. Keep the same source values and mark IDs between states, deliver a numeric summary, and test the actual chart states in both files.

When building lifelike editable objects, use the construction and format checks in [Material realism](../pptx-design/references/material-realism.md). Compare actual SVG and native PowerPoint renders for gradient boundaries, contact shadows and occlusion during motion.

Only make multiple directions when the brief requests them. The survey's ordered axes produce a small set, normally A/B/C, through morphkit.combine.plan_variants(choice). These are complete deck directions, not hundreds of animation candidates. The form lab and combination planning are distinct stages.

Give each candidate its own folder with the PPTX, report.json, sheet.png and motion previews from that candidate's actual slides. Include variant label, short design rationale, changes from the user's preferred first choices, section pattern and QA outcome. Keep comparable moments, source assets and timings aligned across candidates.

Build scripts/compare_page.py from the real reports and preview assets. Do not use hand-drawn Canvas sketches or unrelated catalog GIFs as evidence of the finished candidate's animation. Candidate catalog GIFs are useful in the brief. Comparison GIFs must depict the built candidate.

The comparison page may return a choice through window.openai.setWidgetState on a supported rendered host. On the OpenAI branch that implements this, verify deckcraftCompareChoice and its review_id before accepting it. Widget state belongs to that comparison instance and may not be available in another client. Keep and explain the JSON download or copy fallback. For every client, report whether the user choice actually reached the conversation; do not infer delivery from the visible UI alone.

For a whole-candidate choice from an evidence comparison, run `python compare_page.py --apply-choice COMPARE_DIR CHOICE.json FINAL.pptx` to verify the scene, review ID, and SHA-256 and deliver the exact reviewed file. For a mixed choice by axis, record each selected axis, build the mix, rerun checks, and generate a new preview for that file. Approval of one scene transition applies only to that transition.

## 5. Verify the artifacts

Run checks available in the current host. Record pass, fail, skipped and the reason in report.json. Missing optional renderers are a skipped check, not a pass. Separate modeled motion from PowerPoint playback.

### PowerPoint

- Run lint and motion_lint. Resolve text overlaps, clipped objects, poor contrast, unintended edge overflow, accidental parked objects and motion through text.
- Run XSD validation if schemas are configured. Report clearly when skipped. XSD covers supported OOXML structure and fallback, not native Morph playback.
- Run lo_effects_check if LibreOffice is available. It verifies that effects can be imported there, not exact PowerPoint motion.
- Render a contact sheet. Inspect every slide for focus, hierarchy, variation, typography, preserved artwork and factual accuracy.
- Inspect intermediate motion frames, not just settled slides. Check the intended object identity, pair direction, z-order and object layers at representative transitions.
- Only a slideshow in PowerPoint establishes how its Morph and native effects actually play. Mark it untested if it was unavailable. A schema pass, XML tag, LibreOffice import or simulator is not a substitute.

### HTML

- Export with the full ui.js module, then open the standalone file in a real browser. Check console errors, page count, content, offline behavior and that the chosen toolbar exactly matches show_ui.
- Test slide and section navigation, notes, overview, presenter view, pen, laser, help and browser print/PDF when enabled.
- Test keyboard access, touch navigation and reduced-motion behavior. Do not use the HTML motion simulator as evidence of PowerPoint playback.
- Inspect settled frames and in-between frames for selected scenes; verify that control state follows the current slide and section.

### Comparison and delivery

Show a candidate sheet and a few actual transition previews. Identify which transitions and loops carry meaning. Call out skipped checks and host-specific differences. Deliver only the requested files and any required asset bundle.

Run up to three focused correction rounds. On each round fix the measured cause, rebuild the affected output, regenerate relevant preview, and repeat its checks. If a material issue remains, state it and its evidence.
