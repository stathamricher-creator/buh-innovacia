# Stage 4 — Optical Objects / service page art direction
Base: 1da16ddc2b968b723e5afe094b287f6bb75cc19e

The service pages previously reused one document-stack silhouette for every service. The new artwork generator gives each service its own geometric object and common optical materials. No Blender render is claimed; these are hand-authored scalable SVG assets.

## Implemented
1. Shared optical gradient definitions and color palette.
2. Polished cobalt edge material.
3. Pearl report material.
4. Lime accent with shaded side.
5. Deep navy surfaces.
6. Dedicated grounding shadow on large objects only.
7. Rounded bevel and inner rim geometry.
8. Compact tab art omits tiny detail.
9. Row and full-page artwork share the same service silhouette.
10. Accounting ledger: staggered sheets, register rows, summary and confirmation seal.
11. HR: layered staff ID, portrait, clipped top attachment and approval badge.
12. Management: four extruded bars on an accounting base and a trend line.
13. Restoration: document rows with a marked gap and an optical time/recovery dial.
14. Registration: two input forms converging on one document package, plus seal.
15. Refined magnifier, folder and emblem feature material.
16. Stable namespaced SVG identifiers; no external assets, filters or scripts.
17. Common analytical diagram row backgrounds and accessible pending states.
18. Bank diagram checkmark placement adjusted.
19. Cashflow example chart positions made consistent with a single linear y scale.
20. Staffing diagram milestone emphasis.
21. Restoration missing-document markers and registration path grouping.
22. Theme-adaptive diagram colors; existing descriptions and arithmetic preserved.
23. Five service destinations use shared visual grammar with individual accents.
24. New spacious art stage for each service with restrained optical background.
25. Service hero typography, layout, mobile stacking and buttons.
26. Local in-page section navigation.
27. Editorial lead case and two supporting cases instead of repeated equal cards.
28. Improved work-scope/diagram split and service steps.
29. Explicit outcome panel sourced from existing approved workflow result.
30. Refined FAQ, consultation block, focus, and dark theme.
31. Print behavior for newly introduced navigation and result.
32. All changes made in canonical generators/templates and source CSS, not hand-edited generated HTML.
33. Added source-level artwork and diagram tests; prepared build-level service screenshot coverage.

## Verification and release
Generate CSS, SRI and service pages through the canonical build scripts before running tests. Confirm generated pages and homepage workflow block match. Compare all 5 tab, 5 chapter and 5 page artworks in real Chromium and WebKit, both themes, and 320/390/768/1440 layouts. Verify no SVG ID collisions, labels or artwork clipping. Inspect small icon legibility, gradient continuity, selected state contrast and the dark service CTA. Run the existing full project test suite and `node --test test/ledger-art.test.mjs`. Inspect the actual screenshots, not just code. No Blender, browser or physical iPhone test in this stage. Existing content, contacts, privacy, server, media and main branch untouched. This branch is source-only until generated assets are rebuilt.

## Source validation and size pass
- Executed generator logic with in-memory file and URL adapters, bypassing asset stamping. All five pages, sitemap and homepage were produced; eleven artwork, template and generated-page assertions passed. This is not a full Node or browser build.
- Pruned unused gradient definitions without changing SVG body geometry. Rechecked all 18 variants for references and uniqueness. Homepage artwork markup reduced from 52455 to 45654 characters relative to the first stage-4 commit (not a measured transfer-size reduction).
- Corrected the pending label's dark-theme foreground and moved the cashflow gap label away from the rising line.
