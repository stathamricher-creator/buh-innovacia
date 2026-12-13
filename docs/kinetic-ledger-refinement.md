# Kinetic Ledger refinement — ChatGPT to Codex handoff

Base: 3870445536ba8b54662cfcc7ce1deca4608df1b5. Keep the existing blue/navy/lime visual direction and the original report, service chapters, case illustrations, calculator, contacts and server behavior. This is a refinement, not a new theme.

## Implemented in source (not a browser-verified build)
1. Consistent optical glass tokens for homepage.
2. Dark-theme material equivalents.
3. Restrained rim highlights.
4. Soft depth for navigation.
5. Native WebKit backdrop filter.
6. Opaque reduced-transparency fallback.
7. Save-data header fallback.
8. Responsive hero display scale.
9. Less compressed heading tracking.
10. Balanced heading wrapping.
11. Safer word overflow.
12. More legible hero paragraph.
13. Sentence-case hero label.
14. Strong primary button.
15. Refined secondary glass button.
16. Larger hero touch targets.
17. Contained desktop hero art.
18. Mobile hero art within viewport.
19. 48px playback control.
20. Quick-navigation spacing and edge rules.
21. Aligned section titles and actions.
22. Unified service chapter edge.
23. Chapter spacing.
24. Chapter type hierarchy.
25. Quieter chapter print pattern.
26. Service description line length.
27. Clean diagram surface.
28. Diagram edge consistency.
29. Service action hit targets.
30. Active service full-outline treatment.
31. Case-study spacing.
32. Case heading readability.
33. Case link hit targets.
34. Case illustration size limit.
35. Softer layered report depth.
36. Document row overflow handling.
37. Report control sizing.
38. Reduced hard-offset quiz shadow.
39. Choice target sizing.
40. Progress bar shape.
41. Workflow text legibility.
42. Tabular process numerals.
43. Checklist and FAQ touch targets.
44. FAQ line spacing.
45. Contact layout and target sizing.
46. Visible focus on light and dark surfaces.
47. Anchor scroll offset.
48. Narrow-screen single-column actions.
49. Subtle illustration motion on fine-pointer devices.
50. Reduced-motion interaction fallback.
51. Service-page typography alignment.
52. Service-page responsive grid.
53. Service-page actions and focus.
54. Canvas capability checks before switching from poster.
55. Higher capped backing resolution for Retina.
56. Avoid redundant Canvas resize.
57. Coalesce resize work into animation frame.
58. Start timeline only after visibility observed.
59. Preserve vertical scrolling during touch drag.
60. Handle pointer release/cancellation.
61. Reflect playback state in accessible button.
62. Respect live data-saver changes.
63. Resync on page restoration.

## Required Codex build and verification (do not merge before this)
Source CSS and folio.js changed; generated CSS and HTML asset integrity hashes intentionally remain unchanged until the canonical toolchain runs. This branch is NOT a ready-to-serve build yet. Node 24, npm ci --ignore-scripts, npm run build:styles, node scripts/refresh-assets.mjs, node scripts/build-service-pages.mjs; inspect diffs; run npm run check:styles, node scripts/refresh-assets.mjs --check, node scripts/build-service-pages.mjs --check, node test/site.test.mjs, node test/security.mjs and bash scripts/check-deployment.sh.
Run the relevant installed skill checks after reviewing upstream and installing missing dependencies. Impeccable detector and Taste browser gate are not run. Agent Browser and Playwright are not run. No FPS or WCAG claim.

## Browser acceptance checklist / remaining work
- Baseline main vs branch at 320, 375, 390, 430, 768, 1024, 1440, 1920 CSS px, both themes.
- Confirm hero headline and primary action fit 1280x800. Inspect first screen at iPhone portrait.
- Check dark theme and reduced motion/transparency; no horizontal page scroll; check intentional horizontal service navigation.
- Capture screenshots of all service chapters, story illustrations, quiz states, FAQ, dialog, contact and five standalone service pages.
- Verify Canvas sharpness, document edges, poster-to-canvas transition, touch horizontal scrub, normal vertical scroll, pointercancel, visibility and pause/resume.
- Compare frame times and memory on iOS Safari / WebKit and Chromium before further Canvas optimization. Do not assume larger backing buffer improves performance. Tune DPR cap if needed.
- Profile per-sheet gradient creation and paths; avoid caching CanvasGradient across incompatible transforms. Consider pre-rendered texture atlas only after profiling.
- Verify fallback video codecs and sprite fallback when GSAP or Canvas is unavailable; test autoplay denied and data-saver.
- Verify GSAP/ScrollTrigger behavior, no blocked scroll, no layout shifts; improve timeline only after capturing baseline.
- Verify navigation, service anchors, quiz, report toggle, menu, Escape and focus restoration, MAX links, form on local server using synthetic data, console/CSP/SRI.
- Check service-specific CSS breakpoints against screenshots; keep current visual identity.
- Measure LCP/CLS/INP and compare with baseline; measure frame times on physical iPhone if available. Aim 60fps, do not claim without measurements.
- Run a11y audits and keyboard checks; confirm contrast on translucent glass and lime accents.
- Consider a second pass for new high-quality 3D assets, more polished lighting/materials, and report animation only if reference render improves over existing.
- Review generated diff, commit regenerated artifacts to this branch, open PR or merge only when owner requests. Do not alter production deployment or real data.

## Stage 2
See [Optical Ledger](optical-ledger-stage-2.md) for implemented material/animation changes and additional verification gates.

## Stage 3
See [Motion system](motion-stage-3.md) for whole-site animation, interaction and QA changes.

## Stage 4
See [Optical Objects](optical-objects-stage-4.md) for individual service artwork, service page art direction and QA requirements.

## Stage 5
See [Optical finish](optical-finish-stage-5.md) for the final material system and browser acceptance criteria.
