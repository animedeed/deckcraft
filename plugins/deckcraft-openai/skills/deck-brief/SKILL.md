---
name: deck-brief
description: "Turn a topic or source files into a reasoned presentation brief and storyboard. Survey palette, motif, navigation, section transitions, motion language, HTML controls, and optionally prepare 2–3 built decks for comparison. Use before a new Deckcraft build."
---

# Deckcraft brief

Use this skill for a new deck or when the user wants to rethink its visual direction. Read ../pptx-design/SKILL.md and its references/structure.md before writing the storyboard. Read ../pptx-morph/references/concepts.md when the story needs a recurring motif or visual process. The engine is ../pptx-morph/scripts.

At the start of your first brief in this chat, include one short **Tools** paragraph with relevant setup recommendations and links. This applies to brief-only requests too. Follow [setup](../deck-setup/SKILL.md) and use [companion tool links](../../TOOLS.md). If the current host has not been checked, say so and offer the best optional tool conditionally. For custom HTML animation or UI, lead with [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance#alternative-installation-methods) if appropriate, and mention Playwright only when automated browser QA is useful. For PPTX, recommend PowerPoint when native slide-show QA is needed. If the host already has the relevant tools, say it is ready. Continue immediately with the requested brief.

For thematic graphics, open [Thematic charts and data motion](../pptx-design/references/thematic-charts.md). Start with the subject, extract observable objects and actions, and connect two candidate motifs to the actual metric and smallest readable mark. A catalogue search can suggest a starting point. Use a custom vector mark when the subject needs one. Save the encoding, units, motif, narrative states and motion intent in the storyboard.

For lifelike objects built from editable slide shapes, read [Material realism](../pptx-design/references/material-realism.md). In the storyboard name the main view, support, light source, surface materials and moving pieces. Check one close-up before extending the treatment to the deck.

## 1. Understand the material

Read the supplied source fully. For PPTX, inspect slide text, speaker notes, artwork, layout, transitions and existing animation before proposing changes. For HTML, inspect its structure, controls, assets and behavior. For a long document, record its section headings and evidence before deciding what belongs in a presentation.

Extract:

- audience, purpose, presentation length, requested output format and constraints;
- 3–7 story sections, each with one takeaway;
- the carrier that links the explanation and an 8–14 step chain of meaningful verbs;
- sourced numbers, claims and their source locations. Never fill gaps with invented facts;
- the climax, useful pauses, and one memorable moment per section where the subject warrants it;
- artwork, composition, motion and controls that the user asked to preserve.

Show a short section list with its takeaway and flag factual gaps. For a remix, explain the role of each supplied reference, such as design reference, content source or motion reference. Preserve their distinct roles through the build.

Ask in one compact turn only for decisions that materially change the result and are not already known: trust the recommendation or customize, audience or duration if unclear, PPTX/HTML/both, content or design prohibitions, and HTML toolbar. Do not ask again for information stated in the source or request. If the user has authorized the build, keep moving through brief and storyboard without requesting duplicate approval.

## 2. Explore the existing Deckcraft language

Use the code and references as a curated candidate set, not as a requirement to use every technique.

- Read ../pptx-morph/SKILL.md and choose relevant references from its table. Examples include techniques.md, motion-library.md, vector.md, components.md, web.md and model3d.md when that file exists in the installed package.
- For a visual survey, inspect morphkit.catalog and `python -m lab.previews`. From the engine directory, `python -m lab.index OUT.json` lists available families, tags, authored states and missing optional dependencies without rendering. Search that index by the visual role and intended change, then read the relevant family implementation. Preview assets illustrate their catalog examples; a built comparison checks the actual deck.
- For new inspiration, inspect supplied PPTX files and video frames. Use scripts/refs_deck.py for PowerPoint objects, Morph pairs, animation names and delays. Use scripts/refs_frames.py to identify settled frames, in-between motion, direction and pauses. A single still image cannot establish the motion recipe.
- Search a few independent approaches when the user's wording is open to interpretation. Return 2–4 alternatives with what changes for the viewer, when each works, and a relevant Deckcraft family or recipe. Examples include camera travel across a connected world, a match cut through the same document, or a fade to a spatially anchored detail. Ask which interpretation they mean only when the difference materially affects the deck.
- Do not treat historical totals for lab variants, animation presets, transitions and final deck variants as the same kind of count. The lab generates and groups candidates. The brief proposes only the few meaningful choices needed for this deck.

## 3. Make and explain recommendations

Use morphkit.catalog.auto_brief(topic, sections, audience, minutes, lang=...) as a first proposal when its inputs are known. Inspect its scores and choices. A catalogue match does not replace design judgment. If the suggested motif scores zero, the navigation mismatches the audience, or the reason does not explain this topic, choose or adapt a better option and write a concrete reason.

Choose among:

- a recurring motif drawn from the material, assigned useful roles such as opening, edge pointer, quiet backdrop, evidence and ending;
- one navigation system for the full deck;
- one main transition language used consistently within a section sequence, with a limited and purposeful section-boundary accent if requested;
- a section-specific motion language that clarifies its process rather than decorating every slide;
- layouts and proportions suited to the evidence. Treat thirds, axes, modular grids, leading lines and golden-ratio proportions as possible tools for a composition, not mandatory marks or universal laws. Show diagnostic guides only during composition review.

### Detail and subject-driven motion

Minimalism is an explicit visual choice, not the fallback. Preserve useful source detail and let a material-rich subject establish a world through objects, texture, depth and changing light. Avoid generic card layouts and rule lines where the subject offers concrete forms. Leave readable pauses around evidence.

For every animated scene, storyboard what enters or changes, the settled frame, what remains still, and when motion stops. Tie motion to the subject: bubbles and a settling meniscus for wine; a pulse following the electrical network's actual edges; wind traveling through crop rows. For an unfamiliar topic, derive its own motifs from the source and compare two distinct explanations with the same data before choosing.

The storyboard must distinguish the HTML treatment from its PowerPoint counterpart. HTML may use a continuous `liquid` or `signal` scene and honor reduced motion. PowerPoint needs editable, matched object states and Morph or supported native effects. Do not imply those formats have identical playback where their mechanisms differ.

For visual decisions, give the user a short reason tied to the actual subject and intended reading. Keep it easy to compare. Avoid a generic list of effects with no story purpose.

When customization is useful, build up to three coherent design directions. Change a meaningful combination of composition, motif, palette, navigation or motion language. Preserve the subject and evidence so the user can compare choices fairly.

## 4. Capture the brief

Keep project inputs and outputs in the task workspace, outside the plugin installation. Save brief.json and deck_profile.json in the project work folder. Record the agreed audience, length, format, selected axes, priority order, preferences, prohibitions and unresolved source questions. Use the supported brief schema in the current brief_page.py and compare-page implementation. Preserve older fields when reading an existing brief.

For HTML or both formats, offer the full control panel or let the user customize it. Unless already selected, retain the full panel with slide paging, notes, overview, presenter view, annotations, laser pointer, print/PDF, full screen and help. Capture available toolbar keys, navigation menu, panel visibility and print-notes choice in brief.show_ui. Keep the HTML UI module in every HTML deck.

## 5. Optional visual survey

Offer a browser survey when the user wants to compare visual references or select multiple priorities. Otherwise collect choices in the conversation and keep a normal JSON brief.

From the engine directory, check python -m lab.previews --help and scripts/brief_page.py --help. Build or reuse cached preview assets and keep every path listed in the generated publish.json beside the page. Translate the topic, section labels and audience for the other language while retaining section order. Do not assume the language toggle translates user-provided content automatically.

Clearly label catalog images and GIFs as candidate previews. They illustrate a technique or family; they do not prove that a finished slide or PPTX will use that exact geometry or timing.

The brief page uses standalone HTML/JSON exchange. Ask the user to save or copy its choice and attach or paste the actual result. Do not assume ChatGPT can read browser local storage. Validate the schema, requested format, section names, available catalogue keys, priority ordering, toolbar values, notes and number of variants. Explain and recover from malformed or unknown values instead of silently replacing the user's choice.

The comparison page has a separate host-UI path on versions that implement it. A rendered comparison may call window.openai.setWidgetState to return a model-visible selection when the host provides that API. Check that the returned comparison ID and chosen values match the active review. Keep the explicit JSON download/copy path available. If the widget API is missing, fails, or the choice is too large, use the JSON file or pasted JSON. An embedded widget choice and a standalone HTML page's local storage are distinct mechanisms.

For one variant, merge the validated choice into the brief and write the storyboard. For two or three variants, pass the ordered choice to morphkit.combine.plan_variants(choice). This selects a small set of materially different deck directions. Do not imply that it generates or visually validates hundreds of unique final decks.

## 6. Storyboard handoff

Write a concise storyboard with columns for slide, section, takeaway, composition/layout, recurring motif role, what persists or changes, transition/motion purpose and any process loop. Note speaker-note intent and time where it matters. Keep section navigation and motion patterns coherent across the deck. For a technical process, establish the entities before the chart or numerical result.

Use the storyboard as the build contract. When the user has already asked to build, proceed to deck-build. Otherwise present the design decision for approval before creating deliverables. The storyboard should state which parts come from which reference, and what has been preserved.
