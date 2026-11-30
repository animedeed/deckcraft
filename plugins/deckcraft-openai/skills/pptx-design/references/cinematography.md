# Cinematography as a design toolkit

Use this reference when a deck should feel cinematic, when the viewer travels through a spatial scene, or when a transition needs meaning. It complements `composition.md`, `rhythm.md`, `structure.md` and the Cam/O/Morph techniques in `pptx-morph`; it does not replace them. These are adaptable methods, not laws. Choose the few that clarify this subject and audience.

## Start with the event, then choose the camera

Write one sentence: **what changes in the viewer's understanding in this beat?** Then pick framing and movement that make that change legible. Camera motion is not decoration or a synonym for animation.

- **Wide / establishing view:** establish the world, scale, route, or relationships. A wide view earns its space only when the subject and relevant context remain readable.
- **Medium / working view:** show how a person, object, or process relates to its surroundings.
- **Close / detail:** isolate evidence or a decision the audience needs to inspect now. A detail is useful when inspection matters, not merely because it looks dramatic.
- **Return to wide:** restore context after a detail and show what the new understanding changes in the whole system.

This is a flexible editorial sequence, not a required wide–medium–close formula. A single held frame can be stronger than a sequence. ASC accounts of shot design describe deriving coverage from rehearsed action and its rhythm; adapt that principle by staging information first and choosing views from what the audience needs to notice ([ASC, “Creative Perspectives for Shot”](https://staging.ascmag.com/articles/creative-perspectives-for-shot-1)).

## Camera, subject and attention are separate controls

When a focal point changes, decide what actually moves:

1. **Camera moves; scene stays put.** A push-in, zoom, or crop changes intimacy or emphasis. Preserve spatial relations unless the story calls for a reveal.
2. **Subject moves toward a fixed camera.** The subject gains prominence while the world stays stable. This can imply agency, threat, arrival, or a change in status.
3. **Attention moves without spatial travel.** Change light, contrast, scale, annotation, or focus in place. This is often clearer for technical explanations and avoids fake camera motion.
4. **The viewer travels through the scene.** Use pan, orbit, or graph traversal only when orientation and route matter. Keep a recognizable landmark or axis in view.

Do not conflate a camera push with an object growing. They have different meanings. In *The Talented Mr. Ripley*, director Anthony Minghella's blocking and camera placement alter relative dominance in frame; the useful lesson is to treat staging and framing together, not to copy a shot ([ASC, “Alter Ego: The Talented Mr. Ripley”](https://staging.ascmag.com/articles/alter-ego-the-talented-mr-ripley)).

## Orientation and screen direction

Choose a principal axis for a scene or graph. Keep left/right and near/far relationships stable across adjacent views so the audience can map what it sees. Cross the axis when the crossing itself marks a change of allegiance, phase, or point of view. Before crossing, establish the new view with an anchor, visible path, or deliberate pause. Do not make the audience wonder whether the world flipped accidentally.

For navigation: preserve node identity and edge direction; do not rotate an entire graph just to make a transition feel active. When rotation is meaningful, retain one stable landmark and reveal the new orientation clearly. This adapts the 180-degree continuity convention while allowing purposeful crossings; BFI's Ozu discussion is a reminder that a convention can be broken deliberately when the scene's form supports it ([BFI, “Ozu: Master of Time”](https://www.bfi.org.uk/sight-and-sound/ozu-yasujiro-master-time)).

## Composition, depth and visual hierarchy

- Make one subject dominant in each beat; use negative space and contrast to direct the eye. A broad frame is not automatically useful if the focal subject disappears into its environment ([ASC, “The Art of On-Set Still Photography”](https://staging.ascmag.com/articles/the-art-of-on-set-still-photography)).
- Separate foreground, subject plane and background only when depth explains a relationship or creates a purposeful reveal. Preserve overlap order during motion; decorative elements must not obscure labels or evidence.
- Design space for both the action and the angle from which the audience must read it. Production design and camera placement are coupled decisions, as described in ASC's account of *I'm Dying Up Here* ([ASC](https://staging.ascmag.com/articles/imdyinguphere_productiondesign)).
- Let palette and recurring motif carry information about the world or a change of state. Production design can establish a coherent visual world rather than decorate isolated frames ([ASC, Doug Chiang on *Rogue One*](https://staging.ascmag.com/articles/doug-chiang-on-rogue-ones-production-design-part-1)).
- Balance framing, rhythm, movement and light as one composition. Cinematic rhythm comes from their interaction, not from adding motion to every element ([ASC, Darius Khondji on cinematic rhythms](https://staging.ascmag.com/articles/darius-khondji-cinematic-rhythms)).
- Use typographic scale and weight to establish focus, support and detail. Choose a hierarchy for the actual content rather than enforcing one font-size ratio everywhere ([AIGA, typography and hierarchy](https://www.aiga.org/sites/default/files/2021-03/4D_Typography_FontPairingAndHierarchy.pdf)).

Golden ratios, thirds, diagonals, symmetry, perspective and grids are compositional hypotheses. Try more than one when the choice affects the result. A grid can clarify a system; a deliberate departure can signal a new state. Do not add a diagonal, lens effect, vignette, grain, or depth solely to make a slide look “cinematic.”

## Motion as an editorial transition

For each transition, answer: **what remains recognizable? what changes in meaning?** Then choose the simplest fitting operation from the existing Morph/Cam toolkit.

- **Match move:** keep an object or shape in a consistent position/scale while its role or surroundings change. Useful for continuity across process states.
- **Push / pull:** narrow or widen attention. Do not scale text until it becomes unreadable.
- **Pan / track:** travel along a process or route. The route should be visible or inferable, not a surprise jump.
- **Reveal / occlusion:** uncover a detail from behind or within a larger form; preserve plausible layer order and make the destination clear.
- **Cut / dissolve / hold:** a cut is a clean conceptual reset; a dissolve suggests continuity or blending; a hold gives the audience time to inspect. These are editorial analogies—implement with supported Morph and timing primitives, not simulated film effects by default.
- **Data transition:** preserve mark-to-data mapping where possible. A staged transformation can help viewers track changing relationships; animation is not automatically clearer than a static comparison ([Heer & Robertson, “Animated Transitions in Statistical Data Graphics”](https://idl.uw.edu/papers/animated-transitions)).

Keep motion tied to the narrative, and follow `pptx-morph` for implementation and runtime constraints. Honor reduced-motion settings in HTML; provide a calm, readable state without relying on motion to communicate essential information.

## Compact storyboard prompt

For each important beat, capture only what helps build it:

| Beat | Viewer learns | Frame / focus | What moves | What stays anchored | Transition and reason | Check |
|---|---|---|---|---|---|---|
| 1 | What is the current state? | Establishing / focal object | Camera, subject, attention, or none | Axis, label, motif | Why this transition clarifies the next state | Legibility, continuity |

Avoid a film treatment for every slide. Use this table for the few beats where viewpoint or spatial continuity matters; leave ordinary layouts in the regular storyboard format.

## Worked example: “Из архива в граф”

Purpose: show how source records become a navigable graph. The visual change is **records → extracted entities → relationships → graph**, not a generic zoom sequence.

| Beat | Frame and action | Stable cue | Possible Deckcraft translation |
|---|---|---|---|
| Archive | Wide view of a quiet stack of source pages; one page becomes the focus | Archive stamp or page identity | Establish the space; hold long enough to read the source label |
| Extraction | Move closer to a page region; selected names and dates lift into a clear working plane | Page edge and source ID | Cam crop/push or staged emphasis; source remains visibly connected to extracted facts |
| Linking | Two or three extracted entities are placed apart; a relation line appears between them | Entity shapes, colors, and reading direction | Match-move shapes into position; draw the edge after both endpoints are legible |
| Graph | Pull back to reveal the larger network; the original page remains as a source node or recedes to a clear archive landmark | One source node / motif | Camera pullback or scene expansion; preserve orientation and show that the graph came from the archive |
| Return | Select a graph node; its source passage is highlighted | Same node identity | A focused reverse journey, if useful; otherwise a simple linked detail view |

This is a handoff pattern, not a required five-slide count. If the source-to-graph relation is obvious in one composition, use fewer beats. Keep labels readable, avoid routing edges across important text, and check the graph at overview and close inspection.

## Review questions

1. Can the viewer tell where they are and what changed after each spatial move?
2. Is the focal point clear in the wide view and at the final zoom level?
3. Does the camera move, subject move, or attention shift—and is that distinction intentional?
4. Does a change of orientation communicate a story turn, or would a stable axis read better?
5. Does every visual layer help explain context, depth, evidence, or state?
6. Is there a static or reduced-motion route to the same information?

## Source notes

These sources support adaptable principles, not universal formulas. Their original context remains authoritative; the summaries are design prompts.

- [ASC — Creative Perspectives for Shot](https://staging.ascmag.com/articles/creative-perspectives-for-shot-1): derive coverage from action and rhythm.
- [ASC — Alter Ego: *The Talented Mr. Ripley*](https://staging.ascmag.com/articles/alter-ego-the-talented-mr-ripley): blocking and camera position affect power in the frame.
- [BFI — Ozu: Master of Time](https://www.bfi.org.uk/sight-and-sound/ozu-yasujiro-master-time): continuity conventions and expressive departures.
- [ASC — The Art of On-Set Still Photography](https://staging.ascmag.com/articles/the-art-of-on-set-still-photography): framing must preserve a legible subject.
- [ASC — *I'm Dying Up Here* production design](https://staging.ascmag.com/articles/imdyinguphere_productiondesign): design for action and camera viewpoints.
- [ASC — Doug Chiang on *Rogue One*](https://staging.ascmag.com/articles/doug-chiang-on-rogue-ones-production-design-part-1): visual world and palette as storytelling.
- [ASC — Darius Khondji on cinematic rhythms](https://staging.ascmag.com/articles/darius-khondji-cinematic-rhythms): composition, movement, lighting and rhythm work together.
- [AIGA — Typography: Font Pairing and Hierarchy](https://www.aiga.org/sites/default/files/2021-03/4D_Typography_FontPairingAndHierarchy.pdf): typographic hierarchy.
- [Heer & Robertson — Animated Transitions in Statistical Data Graphics](https://idl.uw.edu/papers/animated-transitions): evidence on when animated transitions help viewers track data.
