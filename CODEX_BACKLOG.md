# Codex handoff — Kinetic Ledger stages 1–5

Work branch: `design/kinetic-ledger-refinement`. Do not deploy or merge until verified and the owner requests publication. Keep the existing identity, contact data, legal content, server and functional behavior.

## Build in a real checkout
Use Node 24, inspect `AGENTS.md` and the five handoff documents. Ensure branch is current; inspect divergence from main without overwriting newer work.
```sh
npm ci --ignore-scripts
npm run build:styles
node scripts/refresh-assets.mjs
node scripts/build-service-pages.mjs
npm run check:styles
node scripts/refresh-assets.mjs --check
node scripts/build-service-pages.mjs --check
node test/site.test.mjs
node test/security.mjs
node --test test/folio-render.test.mjs test/motion-source.test.mjs test/motion-runtime.test.mjs test/ledger-art.test.mjs test/optics.test.mjs
bash scripts/check-deployment.sh
```
Review generated CSS, HTML, security metadata and asset hashes; don't loosen CSP/SRI to make changes work.

## Visual and interaction QA
Use the relevant installed tools after reviewing upstream. See docs/development-skills.md. Run Python Playwright `python test/motion-browser.py` with Chromium and WebKit installed. Compare baseline and new branch at 320, 390, 768, 1024 and 1440 widths; both themes, reduced motion, save-data. Inspect screenshots of five service chapters, fifteen icon variants, all five service destinations, report, quiz, process, FAQ and contacts. Check no text clipping or overflowing navigation. Check Canvas first frame, pause, gestures, fallback, loop seam, tab visibility and motion ownership. Use Impeccable motion-capture and Taste gate if available. Record measured frame times and memory on iPhone separately. Do not claim 60 FPS before measuring. Run accessibility audit and keyboard checks.

## Source work complete, runtime pending
- Stage 1: docs/kinetic-ledger-refinement.md.
- Stage 2: docs/optical-ledger-stage-2.md.
- Stage 3: docs/motion-stage-3.md.
- Stage 4: docs/optical-objects-stage-4.md.
- Stage 5: docs/optical-finish-stage-5.md.
- Earlier source/mocked JS checks: 12 passed. Stage 4 in-memory generator and artwork/template assertions: 11 passed before material pruning; reference/geometry checks repeated for 18 variants after pruning.
- No canonical CSS/HTML generation with real asset stamping, no browser/Blender render or live deploy performed by ChatGPT.
- If a check fails, reproduce and fix the root cause. Do not replace the authored identity with generic design. Keep native scrolling, static fallback, and accessibility. Commit the reviewed generated artifacts to the same branch, then report results and remaining blockers.

## Final optical acceptance
Compare the floating header on light/dark backgrounds while scrolling, with and without data-optics, on desktop Chromium and iOS/WebKit. Check lens geometry, text contrast, menus, focus, reduced transparency, forced colors and economy. Profile actual frame times; prefer native blur if displacement has no clear visual gain. Do not merge a source-only branch: regenerate and verify the canonical CSS/HTML/SRI first.
