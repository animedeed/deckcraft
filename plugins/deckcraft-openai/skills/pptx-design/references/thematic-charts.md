# Thematic charts and data motion

Decide which question the viewer should answer: compare magnitudes, read a distribution, or follow order, flow, or change. Keep units, scales, sources and numeric labels. Identify invented demonstration data.

1. Extract visible objects, processes, places and materials from the source. For a village, try grain, field rows and the barn. A museum may suggest a ticket, room or visitor route. Give at least two meaningful mappings when the choice affects reading.
2. Keep the quantitative encoding separate from decoration. For magnitude, use labelled lengths from a shared zero or counts of equivalent unit marks. For distribution, move the same marks into meaningful groups. Use the same scale across categories. Do not let the changing width or area of a themed shape misrepresent length.
3. Set broad, middle and detail views from what the viewer needs to know at each stage. Preserve a landmark across a camera move. If the camera would obscure data or labels, keep it fixed and bring the object forward. Compare the same material with a simple cut where useful.
4. Author a reusable vector mark from primitives when the subject is new. Simplify the same mark to a dot in dense views. Preserve stable mark IDs, exact values and the legend. Give the figure enough time to settle and remain readable.
5. Export one scene to both PowerPoint and HTML. Review intermediate and settled frames, note any renderer differences, and preserve keyboard access and reduced motion in HTML. Verify file structure and native PowerPoint playback separately.

Use design alternatives that change how the evidence reads. A field of dots sorted into columns shows membership; a labelled column chart supports direct comparison; a thematic symbol can establish the subject while quantities use restrained marks. Reuse the built-in recipes or author a mark and data mapping for a new theme. The catalogue is designed to support selection at scale while reviews use a few comparable candidates for the actual deck.

From the plugin package, run `python scripts/build_thematic.py spec.json OUTPUT_DIR`. A spec supplies `title`, `unit`, and category counts in `values`, with optional `motif`, `layout`, `motion`, `treatment`, and `framing`. For a new subject, provide a normalized outline for `motif`, e.g. `[[0,1],[0,0.45],[0.5,0],[1,0.45],[1,1]]`. In Python a mark factory gives additional control. Place labels outside the dense plot and verify diagram adjacency across all test frames.

For heavily skewed counts, choose `dots` or specify a larger `unit_scale`. A narrow linear strip may obscure individual marks at high density. Keep the exact numeric labels and the unit legend visible.

[Heer and Robertson on data transitions](https://idl.uw.edu/papers/animated-transitions) · [Heer and Bostock on graphical perception](https://idl.uw.edu/papers/crowdsourcing-graphical-perception) · [The production process for Shot](https://theasc.com/article/creative-perspectives-for-shot-1/) · [W3C on reduced motion](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html)
