# S06 — original Taste 2.5.1 CLI execution and contextual review
14.12.2026. **Execution/review complete; original audit NOT a PASS.** This is the exact original S06 scope (execute five upstream tools, read failures, visually review captures, retain reports); fixes and final visual/performance acceptance remain their corresponding requirements. The original reports are not rewritten or suppressed.

## Provenance
Run 49251460685; project checkout 683a99fe53295cc916e9e3a4014ed6ef77e18537; upstream Leonxlnx/taste-skill 952435f63acece7d2fcb4b4d3c1786c1c43603e0. The workflow authenticates all five upstream script blobs and runs them unmodified with the version's native CLI. All five downloaded ZIP hashes and their embedded project/upstream heads and exit codes independently checked:
| Tool | Artifact ID | SHA256 | Exit |
|---|---:|---|---:|
| copy-lint | 16733309737 | 5672de8a61b453ae467591a7adbe424f28711629031c21e6ea7cb82622f43670 | 0 |
| consistency | 16734719620 | 6aac3aa7924aa9efafa853bacf86402ae2eb11bb0d5358426e1323564b7b14d2 | 1 |
| layout | 16733547328 | cff479903260e9fb7260e09f551eeb0bac7b1d845cf0112f9d306a3c496b736f | 1 |
| shoot | 16734655722 | 3698f92ccc1a094442f51811c288ece6724d30325fa206266b78f6624b73163f | 0 |
| perf | 16733522278 | 3520da46102e376b757b21d1597e87105b592973086a6196e49214dee35a1a44 | 1 |

[Unmodified workflow, job logs and artifacts](https://github.com/stathamricher-creator/buh-innovacia/actions/runs/49251460685). Original report members: copy.json, consistency/report.json + annotated crops, layout.json + layout-shots, shoot tiles-light/sections.json and tiles-dark/sections.json + four full-page captures, perf.json. Original artifact retention is 7 days; do not imply indefinite archive retention. This durable document records the findings and exact archive identities.

## Complete failure inventory by rule, not a blanket exception
All 659 consistency records (including the separate narrow 320 collision) enumerated from original JSON: **504 FAIL / 155 WARN**, 156 unique FAIL rule-selector pairs. Width-wise FAIL/WARN 1440 114/37, 1024 61/27, 820 59/20, 768 110/23, 390 103/27, 320 56/21, plus narrow 320 1 FAIL. The grouping below accounts for every FAIL including the extra narrow check; each original record, text, selector, crop and diagnostic remains in the source report. Visual review: 56 first-section viewport tiles (14 sections × two viewport classes × two themes) and representative annotated crops from the actual failure categories at 1440/390 and other widths when available. Not a claim that every one of ~600 crop files was independently visually reviewed. No assumption that visual samples prove a whole category false.

| Classification / original rule | FAIL count | Disposition and destination |
|---|---:|---|
| spill 112; collide 3; empty-visual 1 | 116 | Nested SVG atlas tiles report geometry outside internal clipping viewports; calculator annotated box extends, but art appears inside blue card in sampled captures. One cross-section collision diagnostic points at clipped child, not visible art in sampled text region. Retain all until real rendered bounds and visible overlap review; verify new assets K04/K05, D07/S16. |
| scroll-reveal 112; scroll-linked 2; loop-pause 1; effect-kind 1; hover-move 1 | 117 | Stock service-page prohibition conflicts with approved native optical cinematic direction. Existing hero actually shows pause button in captures, but lifecycle remains unverified. Keep selective semantic motion, no fake blanket PASS. G02/G03/G06/G07/S04/S20. |
| section-height 48; one-section 17; one-heading 1; section-tile 2; hero-screen 5; hero-fill 4 | 77 | Strict exact screen multiples conflict with approved long-form reading, reflow and accessible scroll. Actual opening ends at 842 of 900 px in older snapshot, intentional next-chapter teaser; mobile hero and final CTA still require final C05/I02/S16 checks. Do not force heights or hide content. |
| off-grid 28; container-edges 24; split-pair 24; right-edge 4; top-stagger 2; row-lines 9; flush 12; section-air 9; section-gaps 7 | 119 | Inner padding/eyebrow icon, asymmetric editorial grid and bento heights intentionally vary. Actual hero Canvas exceeds nominal right gutter ~19px; mobile whitespace and some sticky heading coverage visible in samples. Distinguish internal alignment from outer gutter. S02 current grid evidence, K04/S16 final; fix genuine overlap and awkward gaps. |
| heading-scale 14; no-visual 7; visual-caption 5; tilt 6 | 32 | Large 20-year proof typography, illustrative financial captions and purposeful optical angles retained; no new claim about company tenure. FAQ and chooser use text-first content, no obligatory decorative image quota. Review semantic hierarchy and art consistency in K04/K05. |
| nav 6; nav-covers 4; cut-text 4; focus-ring 1; focus-visible 1 | 16 | Genuine accessibility/navigation investigation: horizontal service selector visibly clipped at the right scroll boundary, sticky header overlays parts of chapter headings, CSS focus exception requires context. Existing keyboard fixes/actual UX tests are later evidence, not proof all these states resolved. S10/S11/S12/I04. |
| contrast 6; text-contrast 6 | 12 | Screenshot-based 1:1 busy-ground detector flags readable-looking text; no visual claim of WCAG compliance. Example warning-plane 5.54:1 is above WCAG AA 4.5:1 but below Taste's stricter 7:1. Measure actual worst-case optical backgrounds and control states, S10/S23. |
| button-styles 6; same-action 6 | 12 | Primary MAX action appears on same conceptual family in round hero and soft service variants. Compare semantic role, light/dark and focus, preserve shared token intent. S15/S11/K04. |
| copy-fact 1; forms 1; phone-number 1 | 3 | Do not invent price/statistics or remove real contact to satisfy generic detector. Quiz is intentionally local service recommendation, not a sending form; lead submission remains separately audited. S05/K02/S11. |
| **Total** | **504** | Original FAIL retained. |

Layout: 237 raw findings across widths 1440/1024/820/768/390/320 (65/54/37/35/24/22); 115 edge-left, 47 neighbour, 29 screen-short, 20 screen-height, 12 hero-fold, 6 edge-right, 4 spill, 2 one-sided, 2 neighbour-ground. All six report overflowX=false. The tool misidentifies #services (5417px at 1440) as hero with no h1, so its screen/hero thresholds do not describe the actual opening. Outer hero overhang and genuine spacing remain candidates, not an exemption from responsive QA.

Copy: one WARN (9 eyebrow labels on home); commercial service pages have no reported findings. Keep semantically useful section labels; reduce redundant labels when not needed, no invented marketing claims.
Shoot: all 4 invocations exit 0. Captures confirm actual distinct chapters and existing hero, service selector and financial examples, both themes and desktop/mobile. These are historical snapshot captures, not final V8/updated scenes.

Perf original snapshot: desktop/mobile transfer 894.2/884.9 KiB, 26/24 requests, images 693.4/692.7 KiB; font 58.9 KiB, zero live WebGL contexts, FCP/LCP 200/192ms in original Chrome lab, CLS .014/.000. Original FAIL: below-fold CSS/SVG images 22/23, mobile oversized images 26; desktop oversized 3 WARN, two non-lazy image warnings per width. The below-fold SVG strips are deliberately loaded through IntersectionObserver, so original static rule needs real network waterfall proof; do not remove native retina detail solely by comparing CSS pixel width. Later responsive finance patch 5f8655a1 addresses three full native images with actual DPR tiers, but all remaining assets and motion delivery must be re-measured (J03/J04/S19). No field performance or WebKit claim.

## Follow-up priorities
1. Visible overlap, sticky anchor/focus positioning and real contrast (S10/S12/S23/K04) take priority over strict screen-height house rules.
2. Keep actual functional quiz and contacts; verify semantics, CTA and keyboard against current branch.
3. Re-run the unmodified final audit after all native assets and hero are integrated; adjudicate genuine defects and retained project-specific deviations. S17/S18 are independent Hallmark requirements.
4. Safari packed video 49273549315: four encodes complete, three fail the numerical quality floor at 384, registration fails actual motion context. This format is not accepted. Do not publish or reduce resolution merely to close a point.
