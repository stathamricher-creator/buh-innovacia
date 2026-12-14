# Native studio and paired performance acceptance — 14.12.2026
Read the actual authenticated artifacts, not just CI status. Scope: seven native saved scenes and pinned integrated foundation ef569812 (not final 3.0). Production db3ac17f unchanged.

## B07–B08: studio reproducibility and camera
Run 49200895632 native job success; artifact 16712192997 SHA256 6ce220241a2e4e9f3d61c7fa33d1b1d7b3ff1db9b277a0afaae01a7dd5f94318 independently matched. Seven .blend scene audits (desktop/mobile, accounting, HR, management, restore, registration) have exactly identical six light records and color transform/exposure. All Cycles, transparent RGBA, 1600², metric scale 1.0, orthographic cameras. Service max samples160, hero192. Color AgX Very High Contrast, exposure -.72. These settings are established and reproducible; visual material and geometric defects remain separate B02–B06/B09.
| Light | XYZ | W | Rectangle | RGB |
|---|---|---:|---|---|
| Main silk | -5,6,7 | 500 | 6×4 | 1,1,1 |
| Rake | 6,3,3 | 520 | .65×7 | .65,.85,1 |
| Edge | -3,-2,-5 | 320 | 6×.74 | .26,.49,1 |
| Top | 0,5,-4 | 670 | 8×2 | .79,.93,1 |
| Bounce | -5,-1,2 | 190 | 1×6 | .46,.75,1 |
| Floor | 1,-6,2 | 240 | 6×.42 | .82,.95,1 |
Common striped procedural world, no external texture; stable lighting in saved scenes. Projected bounds normalized hero desktop [.0614,.2598,.9386,.7402], mobile [.0614,.1232,.9386,.8768], service x [.0968,.9032] and all y within [.0967,.9033]. All original image alpha bounds pass and inspected hero images confirm readable ascending columns. These are control settings, not final visual approval.
Geometry findings: five curve objects with 64 nonmanifold boundary edges each (both hero check marks, HR, registration, restore). Accounting and management have zero reported individual geometry issues. BVH surface intersection candidates 17 desktop,16 mobile,4 accounting,9 HR,7 management,2 restore,5 registration; intentional contact must be reviewed separately. Crystal actual Principled IOR1.49/transmission1/roughness.027, no Volume Absorption node; do not claim physical color absorption. Brush/emboss names alone are not proof. Pilot shows seal occlusion; 1006786e replaces hero glyph with a closed mesh and moves it to separate chassis zones, requires new render and native review. Other service curves unchanged, B02 remains open.

## J01–J02: exact paired baseline and repeats
Run 49200067063 both jobs success, artifacts independently SHA256 matched: Chromium 16711993852 dfbe6911de2a83b28caf97313387fe3471eaae2962458d53b1d2e2f3ae678d60; WebKit 16711544372 4b600a1f26c3e3f24cc29cc84efee811be945c490a8fe3dde07d8ede53fbad48. Baseline db3ac17f91a7028d2d6d2e296a993584bd930f0a, candidate ef56981212170747ddb507c22a3d2b470864e4c1. Chromium 143.0.7499.4 and WebKit 26.0; identical version and runner per engine, same localhost unthrottled, same viewport/DPR/theme and cold contexts; 3 repetitions. 48 independent contexts, 144 scenario traces, 24 matched groups, 0 failures, all samples retained. Minimum interval count chromium baseline273/candidate269, WebKit baseline39/candidate173; all meet ≥10 criterion. 6s wall-clock window, first delay, visibility, completion and raw intervals saved. CPU scheduling not controlled; RAF not physical device FPS. This establishes J01 baseline and J02 repeated measurement; final head will be measured again, J07 regression acceptance not achieved.
Selected actual median-of-three group metrics:
| Engine/width/theme/scene | Median ms old→new | p95 ms old→new | Long-frame share old→new |
|---|---|---|---|
| Chromium 390 light hero | 16.7→16.7 | 33.4→33.4 | 28.9%→30.7% |
| Chromium 390 dark hero | 16.7→16.7 | 33.4→33.4 | 30.5%→31.9% |
| WebKit 390 light hero | 40→27.5 | 65→53 | 60.3%→53.8% |
| WebKit 390 dark hero | 25→26 | 47→47 | 49.3%→51.7% |
| WebKit 390 dark services | 16→16 | 77→101 | 10.7%→11.1% |
| WebKit 390 light services | 16→16 | 90→98 | 11.5%→11.6% |
| WebKit 1440 dark hero | 16→16 | 29→29 | 24.2%→32.5% |
| WebKit 1440 light hero | 17→16 | 29→34 | 18.8%→34.7% |
Most Chromium interactions stable; WebKit service tail and desktop hero long-frame share need investigation and matched repeat/profile. Since integrated candidate retains existing hero media, regression cause not established; new CSS/paint or CI load are hypotheses, not facts. Do not remove graphics or relax gates without trace. S19/S21/J05/J07 remain partial/open. No field CWV or physical iPhone claim.

## Original UI/UX Pro Max execution
49201200686 success, artifact 16712088748 SHA256 83d80bc1ad25443a271efd52e88eed8f0e7f830a13cbf8ae5e59fde951f75918 independently matched; upstream dc798091282c826f85948d65968ac75492e62b9d; actual original CLI generated system, DTCG/CSS, five domain results. Initial system Enterprise Gateway/OLED, login and no light default is not appropriate for accounting services site; not persisted/adopted. B2B Service secondary color result fits corporate navy/blue. UX focus-not-obscured AA relevant, chart time-series labels/table relevant, typography result editorial/mobile not appropriate, icons query returned zero. Narrowed once in 13f539e8; review before persisting, preserve local Golos and both themes. S07–S09 not yet closed.
