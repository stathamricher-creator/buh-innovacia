# Living Interface — Financial Experience 2.0 / issue #18
Owner: continue point by point, cinema first. Keep 19-sheet Canvas direction, Golos, Russian copy, colors, existing forms, navigation, MAX, accessibility and security. No automatic publication of this chapter. Source guidance: Taste motion reference (one entrance, meaningful moments, no scroll-jacking), UI/UX Pro Max quick reference (touch, interruptibility, reduced motion), Hallmark (distinctive signature, consistent tokens), Addy Osmani (measure before/after). No CLI audit claimed.

## C — Cinematography (first)
- [x] C1 Implement single editorial hero entrance; verification pending.
- [x] C2 Refine transitions between visual scenes through native anchor navigation and action-triggered changes; no scroll-jacking or generic scroll reveals.
- [x] C3 Refine existing 3D service object choreography, preserving authored transforms; ensure one animation owner and bounded staggering.
- [x] C4 Synchronize process flow and report feedback, cancel stale animations on fast input; no continuous offscreen loop.
- [x] C5 Build one memorable interactive middle-page moment: inspect the anatomy of an illustrative financial report, accessible by buttons and keyboard; use existing report instead of duplicating it.

## G — Optical materials
- [x] G1 Consistent bevels on interactive buttons.
- [x] G2 Contact shadows based on object lighting.
- [x] G3 Press feedback on glass controls.
- [x] G4 Unified reflections without moving blur or permanent shines.
- [~] G5 Unified CSS stage lighting and contact shadows; authored Cycles texture lighting has not been re-rendered.

## I — Interaction
- [x] I1 FAQ answer transition without height animation or hiding essential content.
- [x] I2 Service chooser step transitions with interruption and focus restoration.
- [x] I3 Interactive document flow on explicit input.
- [x] I4 Copy-contact confirmation with accessible status.
- [x] I5 Service selection visual feedback, touch and keyboard parity.

## P — Engineering
- [x] P1 Shared motion durations and easing, avoid overshoot.
- [x] P2 Stop offscreen/hidden effects and lazy-decode heavy art.
- [~] P3 Added interruption regression assertions; execution pending.
- [~] P4 Added mobile tap and desktop keyboard regression paths; real-device review pending.
- [~] P5 Three repeated frame pacing samples and visual/browser regressions configured; results pending.

## Gates per point
Source diff; build/integrity; unit/security/functional; Chromium/WebKit at 390/1440, narrow/tablet and no-JS; reduced motion, theme, touch/keyboard; no extra layout shift or unacceptable performance regression. A code checkbox is not a passed CI result. Never claim 60 FPS without actual evidence. Keep release branch separate; publish only verified head with explicit release approval.

C2–C5/I3 code: explicit service selection acknowledgment, bounded 3D assembly using individual transforms, report cancellation, evidence inspector integrated into existing report. Touch/keyboard/no-JS checks authored; CI pending. No new hero loop or generic scroll reveals.

I/P code: scoped cancellation of offscreen effects and detached quiz nodes, copy feedback after clipboard success, native selection/FAQ interactions, shared motion timing roles, forced-colors cancellation. CSP-safe test polling instead of evaluating strings; no CSP changes. CI pending.

G1–G4/P5 code: shared static optical material tokens, one upper-left key light, contact shadows, press feedback with reduced-motion fallback, removal of pointer-position reflection repaint, repeated performance samples. Carried over isolated interpolation hypothesis from release branch, preserving canvas resolution and all 19 layers. G5 needs rendered review; P3–P5 need actual test results. No claim of full scene relighting or measured performance improvement.

QA follow-up: CI 49154630412 completed static/function/security checks and captured 96 browser screenshots before failing on a broad hero-descendant animation assertion. Label the three editorial entrance animations explicitly, assert finite timing, final computed opacity/translation and reduced-motion behavior; diagnostic scope no longer includes unrelated control transitions. No CSP relaxation or change to hero choreography. Rerun required.

Visual review, artifact 16692792967 (96 captures produced; inspected representative Chromium light/dark mobile and desktop sections plus three mobile service pages). Hero fan and editorial hierarchy visible, report evidence readable, no obvious clipping in inspected screens. Refinement: chapter links now a clear editorial next-step rail, mobile rows >=52px, SVG arrows and focus, stronger dark-theme distinction between ongoing and one-off work. Existing service navigation gets consistent touch spacing. No new raster art or network dependency. Updated screenshots and WebKit verification pending. G5 remains partial: CSS lighting aligned but Blender/Cycles textures not re-rendered.

Release integration and performance acceptance: reconciled with published main 5e565e144ea5d844042c486b0df70310c6f3497f (PR #19); the Canvas renderer is byte-identical to that release. Preserve release performance documentation, keep candidate generated files under its canonical builder. Measure hero plus comparable report assembly/reset and calendar-scenario interactions against actual main. The new report evidence interaction has no baseline equivalent; report its metrics separately. Samples measure browser requestAnimationFrame pacing after scroll settles and programmatic button activation, not physical touch latency or GPU FPS. Real keyboard/touch remains in the browser regression suite. No arbitrary FPS pass claim. Full CI and screenshot review required before release.

Urgent pre-release: CI 49155511562 observed actual WebKit title/lead/action animation clocks stuck at zero. Finite WAAPI deadline restores authored final state even if timeline stalls; clear deadlines on finish/cancel. Browser assertion unchanged. Genuine Cycles rendering pipeline for five service objects at 960×960 per layer (existing shared studio rig, exposure aligned to board/calendar, denoising enabled). Five original light atlases remain on landing and low-density service screens; only high-DPR large service scenes select native high-resolution assets with decode fallback. 240KB per atlas transfer ceiling, no upscaling, SHA fingerprints and server allowlist, dimension and DPR browser checks. Canvas hero unchanged. Render pipeline and screenshots must complete before closing G5/Retina. No new render or performance result claimed yet.

Release QA, run 49160831606: all five authenticated original 960px Cycles atlases reused with SHA-256 verification; canonical/SRI, functionality/security/deployment, all Chromium/WebKit browser checks and repeated hero measurements succeeded. Generated candidate 5c5194d includes the five atlases. Hero median interval was unchanged in all four environments; Chromium desktop p95 16.8→33.2 ms (frame count 1588→1576; individual baseline runs already varied 16.8–33.3 ms). Mobile WebKit p95 46→45 ms; LCP 1231→785 ms. Calendar desktop WebKit single-sample p95 25→46 ms. Optimize chart animation to composited surfaces instead of per-frame SVG stroke repaint, avoid redundant hero style writes and repeat each interaction three times; no Canvas changes. New tests and visual audit pending; physical iPhone not tested.
