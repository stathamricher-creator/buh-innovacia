# Stage 5 — Optical finish / release candidate source
Base: 0903fa29df69273a9d8a95787cea9dfd07a639df

## Implemented
- Central light/dark optical tokens: face tint, rim gradient, inner bevel, contact shadow, reflection, control material and selection colors.
- Floating header: one live backdrop layer, static edge highlights with mask fallback, no duplicated live filters on nested buttons.
- Secondary buttons, theme/menu controls and replay button share static optical material. Preserve existing primary actions and service-specific colors.
- Report, questionnaire, document diagrams, service content and FAQ remain readable paper/solid surfaces. Menus and dialogs use stable opaque cores.
- Service artwork stage gains restrained static specular reflection. No per-frame shader, new libraries, media requests or animation loops.
- Replace mismatched capsule normals with a rounded-rectangle signed-distance calculation; neutral interior and outside; bounded edge displacement.
- Optional desktop Chromium enhancement gated by CSS capability, pointer, viewport, motion/transparency preferences, forced colors, visibility and data-saver. Native blur on Safari; narrower blur budget on touch. Cache only the latest map, regenerate on debounced size change. Failure removes enhancement flag.
- Remove old conflicting CSS displacement rule. Layered glass stays readable without enhancement, reduced transparency or save-data.
- Added deterministic source tests for neutral lens center, edge symmetry, bounded map and preference gates.

## Remaining
This is an optical approximation, not physical ray tracing or a guarantee of premium visual quality. Real Chromium and WebKit screenshots, contrast samples on moving backgrounds, physical iPhone test, and frame-time profiling are required. The optional SVG backdrop filter may be ignored by some browsers; disable it if render or performance is worse. Full canonical build, asset stamping and browser QA remain pending. No changes to main, server, media or deployment.
