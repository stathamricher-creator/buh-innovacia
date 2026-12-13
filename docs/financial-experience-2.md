# Financial Experience 2.0 — pass A
Issue #18. Candidate starts at verified Financial Clarity build 442be69bb66909978c18f7b49098bf4a0f5d933c, including the arrow/calendar corrections. Main at start: 003eadfab33c949f8b2101222d25b2acd0c86355. Do not publish this chapter automatically.

## Change
The Cycles plate animation was requesting animation callbacks throughout the stationary final quarter of each 8.2s loop. Its last visible motion ends by 75%. Preserve the existing poses, texture resolution, movement and timings; sleep through the resting interval and wake one frame before the next cycle. Preserve exact playback time when paused during the rest, and cancel both the pending timer and frame when offscreen/hidden/paused. Add boundary regression tests.

## Measurement
Use the existing same-runner Chromium/WebKit harness, with the verified candidate as baseline. Wait for Prism on both versions, sample two loops (16.4s), report frame pacing split by presence/absence of inline style mutations. Mutation grouping is a diagnostic proxy, not a GPU trace; it may itself introduce overhead. The prior mobile WebKit regression's root cause is not yet established. This isolated change targets demonstrably redundant callbacks, not a proven FPS fix. No 60 FPS claim until measurement.

## Instructions
Read AGENTS.md and docs/development-skills.md; upstream Superpowers systematic-debugging, Addy Osmani performance-optimization, and Anthropic Webapp Testing skill text read and used for bounded hypothesis, baseline and browser tests. Local skill-specific CLIs and Blender not executed. Other design skills deferred until visual implementation; existing materials remain unchanged.
