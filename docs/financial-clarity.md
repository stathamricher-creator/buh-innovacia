# Chapter VI — Financial Clarity
Base: 9c6a0585a247678fa4638d08da3350f84da22f93; production main remains untouched. 
Objective: expand the site with useful visual demonstrations of accounting and finance, maintain the cobalt/navy/lime optical design language, and avoid fabricated claims, testimonials, prices or client data.

## Implemented pass A
1. New narrative chapter: why a positive ending balance does not eliminate a cash gap.
2. Three illustrative payment-calendar scenarios, same inflows/outflows and ending balance.
3. Precisely scaled SVG plot, zero axis, negative point, accessible balance list.
4. Conditional payment timing, explicit label that the deficit is not an overdraft.
5. Native buttons with pressed state, keyboard focus, a polite announcement.
6. No-JS full static content; no personal data, storage, requests or extra client dependencies.
7. Reduced-motion handling and dark-theme contrast tokens.
8. Responsive editorial split, mobile layout, clear chart scales and local service link.
9. New regular-vs-specific support section based on the existing catalog.
10. Two custom authored SVG illustrations, shared materials, asymmetric layout.
11. Real links to service page and existing quiz.
12. Footer navigation to both new chapters.
13. Extend Chromium/WebKit browser tests and screenshots; source tests for examples and links.
14. Separate automatic CI build, security tests, Docker smoke test and browser verification.

## Planned passes (not yet implemented)
15. Review screenshots against current main, check 320/390/768/1440, light/dark/reduced motion.
16. Audit chart readability and negative/positive semantic states.
17. Test scenario keyboard interactions, screen reader announcement, static no-JS.
18. Compare actual file sizes and resource loads; do not claim measured FPS.
19. Improve section transitions and spacing so the extra length remains deliberate.
20. Audit existing decorative motion for interruption and unnecessary loops.
21. Refine mobile fixed header and long-page navigation without trapping scroll.
22. Improve service page cross-navigation and decision-making flow.
23. Add one content-rich visual chapter showing deliverables only if supported by existing catalog.
24. Refine five service objects with screenshot-guided corrections.
25. Compare SVG and existing raster materials; no Blender claim without renderer.
26. Audit contrast, keyboard focus, text zoom, large text and no-JS states.
27. Compare LCP/CLS and animation frame times on target devices; record baseline.
28. Run existing security and server tests after any build changes.
29. Review artifacts, remove redundant styles, record every issue and fix.
30. Only release after explicit owner approval, successful build and visual review; preserve rollback commit.

## Handoff
Branch design/financial-clarity. CI may save canonical generated files to this branch only after successful checks. No automated publication to main. The design skills' upstream guidance was read; local automated skill-specific detectors not executed.

## Pass B — hardening
- Explicit shaded below-zero chart zone, all example values unchanged.
- Self-contained SVG gradient definitions in each format illustration, avoiding cross-SVG dependencies.
- Narrow 320px layout: wrap balances into two rows, stack transaction metadata.
- Browser tests at 320 and 768, keyboard activation, and no-JS fallback. Added chart-coordinate and local-material assertions.

## Pass C — six parallel design directions
1. Content: new catalog-backed results chapter; five real outcomes, no invented clients or guarantees; generation markers in canonical script.
2. Art: authored multilayer document/seal illustration, shared palette, five distinct compact result icons for navigation (no filters or media downloads).
3. Motion: use existing WAAPI observer for two format illustrations and new result art; chart trace only on actual scenario changes; no initial offscreen CSS trace, respect reduced motion and hidden tabs.
4. Page architecture: new chapter before format comparison, deliberate spacing, footer and mobile menu links, related next actions.
5. Mobile/service pages: compact result rows, dynamic viewport/safe-area menu height, related service outcomes and links generated on all five destinations.
6. QA: five-link/no-JS checks, mobile narrow container checks, screenshot capture of new chapter and related navigation, source validation. Browser comparison, actual contrast and FPS still pending.

## Pass D — optical studio and measurable QA
- Hero: orthographic camera with yaw/pitch, projected sheet thickness, softer fan trajectory, reflective rim inset, report chart frame, one clipped animated glint using a cached texture. Canvas 2.5D, not a Blender render or physical refraction. No extra media requests.
- Service objects: precise bevel highlight and vertical facet on detailed variants, existing tab detail budget preserved.
- Infographics: distinct matched/negative states in bank reconciliation and cashflow, negative zone, HR milestones, theme/forced-colors tokens; all business examples unchanged.
- Payment calendar: six chronological snapshots including Wednesday, step chart for day-end balance rather than fictional continuous changes, larger chart labels and 3-column mobile balance list. Exact coordinates verified in tests.
- Performance: added synthetic Chromium/WebKit frame pacing, hero phase capture, resource sizes and supported paint/shift observations at DPR 3 mobile and DPR 1 desktop. Measurement harness, not proof of speedup or real iPhone FPS. No new runtime dependency.
- CI: old runs check remote branch before writing generated assets; do not overwrite newer commits. Prior run passed browser tests but its push was rejected because branch advanced.

## Skill usage
Read upstream guidance from Taste Skill (composition and authored focal motion), UI/UX Pro Max (chart readability, touch, responsiveness), Hallmark (distinct identity, no fabricated claims), Impeccable craft-floor and animate (material depth, purposeful finite motion), Addy Osmani performance-optimization (measure before optimization), Superpowers systematic-debugging (diagnose failed write from logs), Vercel Web Design Guidelines (semantics/focus/reduced motion), and Anthropic Webapp Testing (repeatable Playwright checks). Existing Playwright CI is used; skill-specific detectors, Open Design catalog, Agent Browser CLI and Blender were not run. No claim of installed skill runtime or full visual signoff.

## Pass E — screenshot-led studio finish
Reviewed real Chromium screenshots from run 49142193495 (artifact 16688570740, revision b97b5b8e). These precede later passes; they are evidence for the observed visual issues, not proof of the newest revision.
- Static white hotspots on primary buttons and report controls replaced with narrow specular edges; hover light only on fine pointers. Avoid a glowing blob in the reading plane.
- Desktop cashflow board compacted, plot centered and chart aspect retained; mobile balance layout retained.
- Process artwork given actual extruded edge silhouettes, polished outlines and layered calendar/report geometry. Mobile process copy uses full card width instead of a narrow column.
- Service art stage: less floating-card shadow, smaller mobile stage, focus on the object itself.
- Fixed HR checkmark coordinates, added consistent restoration matrix success marks.
- Capture isolated sections without sticky header obscuring the screenshot (test-only CSS). Real hero still includes navigation.
- Added baseline vs candidate synthetic performance measurements on the same runner, pinned to released 9c6a0585. Cancel stale branch runs instead of building outdated revisions; non-force push remains.
- Taste / Impeccable: screenshot-led hierarchy and material restraint; Hallmark: individual art direction; UI/UX Pro Max and Web Design Guidelines: chart and mobile readability; Addy performance: compare against baseline, no claimed gain before results; Webapp Testing: reproducible review captures. Open Design and Agent Browser runtime not executed.

## Pass F — layered choreography and render reuse
- Diagnose failed run 49143608471: canonical build, functional and security tests succeeded; the isolated screenshot helper attempted a CSP-blocked inline stylesheet. Fix test helper through CSSOM with restoration in finally. Production CSP and SRI are unchanged.
- Individually stagger sheet trajectories so the upper layers settle first and all converge into the same stack. Report, seal and rim reflection share the top sheet projection.
- Separate stationary geometry from dynamic report feedback. At settled geometry and on backing buffers no larger than 5 MiB, composite the static stack once. Subsequent chart-only frames use one cached blit rather than 39 static blits. Cache invalidated on resize and texture-tier change; theme key rebuilds when necessary. Large buffers retain direct rendering. Not an FPS or GPU memory claim.
- Avoid redundant hidden/offscreen redraws and safely handle interrupted pointer capture.
- Extend mocked rendering tests to check both cache and direct rendering paths, and projected scene bounds. Extend frame sample to 9.2 seconds to include a full loop.
- Guidance applied: Impeccable animate (finite, meaningful stagger), Taste (one primary focal movement), Addy performance (bounded cache and baseline measurement), Superpowers systematic debugging (CSP failure), Webapp Testing (reproducible browser captures). No physical iPhone, Blender or skill-specific runtime checks.

## Pass G — three authored graphic upgrades
1. Old scene: rebuild the process calendar as a layered optical object: extruded cobalt body, polished binding, porcelain face, legible day labels, separate dimensional check seal. Explicit local gradients, no dependency on another SVG.
2. New animation: finance dashboard beside cashflow explanation. A beveled screen with six decorative bars and a separate floating result card. The displayed ending balance matches the clearly labelled hypothetical example (80,000 ₽ in every scenario); artwork is decorative, the real chart remains flat and accurate. Finite, staggered entrance and a small state-change response only when the artwork is visible. No autoplay loop or new JS dependency.
3. Icon and type pass: five small service models replace the outline-only result icons on home and all five service destinations. Solid side faces and status accents, theme tokens, no tiny lettering or per-icon filters. Golos and tabular digits for chart labels and compact numbers; hierarchy strengthened without changing data.
- Browser tests capture new objects in both engines, responsive layouts and themes; source tests check unique gradient IDs and references. Motion remains static under reduced motion/economy/no JS.
- Skill guidance: Taste (one authored object per scene), Hallmark (distinct silhouettes, color tokens), UI/UX Pro Max (legible data, separate decorative and actual charts), Impeccable Animate (finite meaningful assembly, independent layers), Vercel guidelines (accessible fallback), Addy (bounded work), Webapp Testing (captures). Skill-specific CLIs not run. The web art is SVG/2.5D; separate actual Blender preview workflow is for look development only, not production publication.

### Offline 3D look development
Added separate artifact-only Blender 4.3.2 Cycles job for calendar and dashboard. Real bevelled meshes, shared studio lights, multiple independently keyframed parts. 12 frames per scene at 720×540 and 24 samples; these are look-development samples, not production 24/60fps clips. No write permission and no production media updates. Review frames and decide whether to promote after browser/performance acceptance. Blender execution remains pending until CI confirms success.
