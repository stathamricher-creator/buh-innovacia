# A02 / B01 / C06 / G01 — implementation contracts and reproducibility
Verified source baseline ef56981212170747ddb507c22a3d2b470864e4c1; source inspection head d1582799c1554019ad056ab12a969ec05dac9fc1. Date 14.12.2026. These are completed planning/inventory requirements, not proof of final art or performance.

## A02 — map of actual visual hierarchy
Inspection of all 8 public HTML files at the pinned baseline, not a generic sitemap. Existing main copy and business functions are preserved. Primary = product image or financial meaning. Secondary = supporting illustration. Quiet = predominantly text/control with no competing 3D object.
| Section | Role | Art direction / invariant |
|---|---|---|
| .hero.wrap | Primary | One instrument and two existing CTAs; no new competing objects |
| #services | Secondary | Five distinctive native service objects, functional selection remains primary control |
| #situations | Quiet | Concrete client situations; legibility, no hero reuse |
| #example | Primary data | Documents to actual sample report; preserve reconciliation |
| #reportAnatomy | Secondary data | Evidence structure; use factual labels |
| #cashflow | Primary data | Calendar and scenario selection; numbers before graphics |
| #choose-service | Quiet functional | Wizard, result and accessible states; no decoration obscures selection |
| #advantages | Secondary | Route and steps; progress follows natural scrolling |
| #deliverables | Secondary | Distinct result scene, clear outcome |
| #formats | Secondary | Distinct delivery formats, restrained visual density |
| #prepare | Quiet | Checklist and readable headings |
| #about | Quiet | Existing verified company copy |
| #faq | Quiet | Expandable text and focus |
| #max | Quiet action | Contact CTA, no fictional claims |
Five service pages (buhgalterskoe-obsluzhivanie, kadrovoe-obsluzhivanie, upravlencheskiy-uchet, vosstanovlenie-ucheta, registraciya-ooo-ip): .service-hero primary individual object, .service-map secondary diagram, #service-cases and #service-steps quiet explanation, .service-faq and #service-contact quiet text/action. Related services secondary navigation. privacy.html and consent.html: legal reading plane, no cinematic decor. Actual markup inspected on each; browser inventory in 49200895632 is a separate A01/A06 acceptance requirement.

## B01 — reproducible inputs and dependency chain
All paths and Git blob SHAs from pinned source; these are Git blob IDs, not bare-byte SHA256.
| Input | Blob | Role |
|---|---|---|
| scripts/render-optics.py | 9ee72cfdada075dc706ef1affbb84a9b81267bc8 | Factory reset, camera, AgX, world and six lights, geometry and Principled materials; no imported external textures |
| scripts/render-prism.py | 4fb6d717ad96b2fb83035de03e5841ccc0d0cf07 | Executes common render-optics.py, then legacy independent layer geometry; DRAFT and SPP affect render |
| scripts/pack-prism.py | ef140d65c29d4a64dd6d38d991657e35d885832d | PIL LANCZOS transparent WebP atlas; asserts ≥2 px crop margin, fixed tile order, 5 service thumbnails |
| scripts/install-render-blender.sh | 9ffe64b428c9ccf9a700c3b935441b188a107b28 | Blender 4.3.2 Linux x64 and official SHA256 check |
| scripts/render-optical-v3.py | 3ad9872d05ccda1548bcd3cbd21081d266fdddb7 | New pilot geometry executes common studio; 1600²/160 samples |
| scripts/render-optical-hero-instrument.py | 94c16f0e7ca389e0ee85fd025c4cf92a99703f84 | Independent desktop/mobile geometry executes common studio; 1600²/192 samples |
| .github/workflows/optical-hero-instrument.yml | 1c5093120760abe391bb83a905d71d1b11ce4a0a | Pins runner, checkout, Blender version, official checksum/mirror, Pillow 11.3.0 |
| scripts/assemble-optical-v3-staging.py | a1338caa6dfe452d628af91a0f7bfeae0a11a552 | Authenticated RGBA input, LANCZOS, quality92, method6, alpha100, 384/896 and 640/1200 |
| styles/tokens.css | 8d167e57828958e281f784fcdda464b70073502f | Shared light/dark palette, spacing, material/typographic roles |
| styles/optical-v3.css | 2e7ca8754b9956ab01d617132d9624885eb0e28d | Candidate design variables and scope |
| scripts/marks.mjs | 53bfa178cfa67117f6003355662351e921b71e35 | Select responsive native art for service page; keep vector functional controls |
| package.json | b5d0a6ede20704d1c47f6184203220515be8e842 | Lightning CSS 1.33.0 canonical style build |
Reproduction: pinned checkout; fresh Blender 4.3.2 binary verified against official checksum; unset DRAFT and use explicit RENDER_DIR; blender -b -t N --python-exit-code 1 -P scripts/render-optical-hero-instrument.py -- desktop (mobile separate). CPU thread count and exact runner environment recorded in log; no byte-identical result promised across hardware. Source inputs include target, environment, renderer, transitively executed studio, version/checksum, color and world, all saved .blend files, encoder/quality and output sizes. Authenticated outputs: run 49199978923, desktop artifact 16711888874 archive sha256 d542c34d3acf4babd1281b9cdef7bfb00cb351ab926c8d63c71994806197edfb; mobile 16711714764 a08ce3ab0ffe227f5349f6251d197aba179c80463dadfc38d4a7ddf40cd7212e. Archive digests independently matched. Technical validation: desktop alpha [97,414,1503,1186], mobile [97,196,1503,1404]. Both 1600² native. Audit actual geometry in 49200895632; material correctness B02–B09 is separate.

## C06 — authored storyboard, not rendered motion
Distinct desktop and mobile composition. Target pilot 48 native frames /24 fps, 2 s, separate cameras fitted to all-frame evaluated geometry. Existing 48-frame study 49193308079 validated the delivery mechanism; do not reuse it with changed geometry. Timing below is a design contract to test, not a final motion approval.
| Frames | Intent | Motion |
|---|---|---|
| 1–8 | Ready state | Chassis stable; source papers remain readable, slightly separated |
| 9–18 | Documents to order | Source papers align with ledger, finite translation and ≤8° rotation |
| 15–29 | Analysis | Report settles; four columns rise sequentially from anchored bases, preserve geometry and scale proportion |
| 27–39 | Verification | Seal enters clear front-right reserved zone, aligned check readable, no occlusion |
| 40–48 | Final | Stable composition, no unnecessary loop or overshoot; poster matches last frame |
Keep every major object in view; avoid detached seal and overlapping print. Desktop native pilot has wide silhouette and readable rising columns; mobile has denser but independently authored silhouette; both currently obscure the seal, which must be fixed before accepting C01–C05 or rendering full production motion. Use staged local group transforms rather than globally spinning the scene; camera stays fixed; all-frame preflight. Existing Canvas remains fallback. Motion code/technology/real browser acceptance is C07–C10/G02–G07.

## G01 — motion timing table
Current source inspected theme.js blob a4655f7c549406c5db1ec8bf41d83c5a18a1d34c. Existing timing tokens feedback150, step240, arrival440, acknowledge300; easing cubic-bezier(.16,1,.3,1). Preserve fast interaction and existing state cancellation. Proposed new scene timing is distinct from measured 2.0 timings.
| Interaction | Target ms | Current evidence / rule |
|---|---:|---|
| Press/hover | 90–150 | Existing living-press90/living-return150; no layout shift |
| Micro feedback | 150 | TIME.feedback |
| Quiz/accordion transition | 240 | TIME.step; existing staggers ≤72 |
| Cashflow scenario chart | 260 | Existing opacity transition; totals220 |
| Report inspection / confirmation | 300 | Existing report inspection and TIME.acknowledge |
| Report rows | 280–340 | Existing stagger48, cancel stale effects |
| Hero editorial copy | 360–540 | Existing actions360, lead410, headline540; no forced waiting |
| 3D service entrance | 440–680 | Proposed finite one-shot, independent parts; no looping |
| Seal verification | 300–440 | Proposed localized movement; avoid low-contrast seal |
| Full hero narrative | 2000 | 48-frame storyboard above; not universal feedback timing |
| Route reading progress | scroll-linked | Native scroll, RAF only when visible; no scroll-jacking |
Reduced-motion: final pose immediately, no staged movement; visibility/offscreen: cancel or pause; rapid input: latest state wins. Do not equate render FPS with display FPS. Validate actual motion and perf separately.
