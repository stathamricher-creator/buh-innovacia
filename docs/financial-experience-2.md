# Financial Experience 2.0 — optical format chapter (issue #18)
Continuation of the original plan after the owner rejected the Prism hero. Base b56ca647be2d02d075cd6ab15c3da09c344242fd; the separate release branch owns publication. The older design/financial-experience-2 experiment targeted the superseded Prism renderer and must not be merged as-is.

## Implementation
Replaced the two flat format illustrations with different, layered SVG compositions: three bound ledger sheets and a document with a beveled inspection lens. Local gradients, etched rims, physical offset edges, highlights and shadows; no live filters, new images, network requests or runtime dependencies. Retained the original semantics, Russian copy, destinations and responsive layout; mobile typography and spacing refined. Added source and browser regressions. Hero code unchanged relative to restoration base. The artwork is SVG, not a Blender render.

## Guidance and limits
Project AGENTS.md and development-skills.md; previously retrieved upstream UI/UX Pro Max (responsive/touch and contrast), Taste (visual craft, quiet motion; explicit 3D brief overrides general service-site art direction), Hallmark (tokenized colors, distinct compositions and reduced-motion). These are source-guidance adaptations, not full CLI runs or certified visual audits. No new tools installed. Browser screenshots and performance evidence pending CI. No release without separate approval of this chapter.

## Pass B — editorial typography and icon family
Kept local Golos variable font (Cyrillic and Latin, no new font transfer), introduced named display/section/body weights and tracking, improved prose line-height and simplified seven existing passages without adding claims. Rebuilt five shared 36-unit optical symbols in the generator so landing and all five service pages stay consistent. Larger 44–48px icon surfaces, bevel and glint, simplified marks, no filters or network assets. Forced-colors adaptation and explicit test assertions. Existing hero animation, links, financial figures, service catalog and backend unchanged. Source guidance: UI/UX Pro Max readable type/contrast/touch; Taste hierarchy and direct copy; Hallmark tokens and distinctive marks. No skill CLI executed; browser checks and rendered review pending.

## Pass C — Living Interface, cinematic entrance
Implemented roadmap C1: one-shot editorial entrance on the home hero, 540/410/360ms with 0/100/170ms delay; opacity never below .88 and motion <=10px. Skip on reduced motion, forced colors, economy, deep link or restored scroll. Existing native animation owner/cancellation, no new dependency, no Canvas alteration. Added VM and Playwright regression tests. Roadmap: docs/living-interface-roadmap.md. No claim of visual approval or FPS until CI.
