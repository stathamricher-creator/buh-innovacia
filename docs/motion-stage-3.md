# Stage 3 — Motion system, interactions and service detail
Base: 148560a6afca9af9256743d1e987ff04c444d011

## Motion thesis
Preserve the cobalt/navy/lime kinetic ledger. The hero remains the only repeating authored focal sequence. Secondary artwork explains a service or process once as it becomes visible. The report and questionnaire communicate actual state changes. No pinned scrolling, no blanket text fades, no added runtime library.

## Implemented
- Replace the overlapping GSAP scroll and entrance timelines in theme.js with bounded native Web Animations for artwork and a single requestAnimationFrame process signal. The hero retains GSAP.
- One active animation per element, canceled when superseded, reduced motion enabled, save-data enabled or tab hidden. Content defaults to fully visible. Existing SVG transform attributes are not cleared.
- Five service covers: short icon settling and controlled background pattern reveal; each diagram traces actual solid reconciliation paths while dashed unresolved lines stay semantically unchanged. Data labels receive a short opacity transition.
- Case artwork has one restrained entrance, with layer-specific opacity, and no competing CSS hover transform.
- Process illustrations reveal their existing parts sequentially. Native scroll progress controls the decorative signal; the active milestone follows reading position on mobile. SVG path positions are sampled once, not evaluated every frame. Fewer decorative rings on narrow screens.
- Report: interruptible incoming rows, paced total confirmation, simplified CSS transition, correct ARIA state before motion event, no animation of arithmetic or invented data. Distinct paper surface, tabular totals and lime result accent.
- Questionnaire: direction-aware transitions for forward/back navigation, no empty initial state, short result reveal, guard against back from first question. Visible selected/focus states, consistent option spacing and progress bars.
- Checklist/FAQ: finite open feedback, selected states and count presentation; no animation of layout height.
- Navigation: target lock during requested section scroll, canceled by user scroll or timeout; no competing smooth-scroll requests from passive index updates, mobile sticky offset restored, no forced movement of focused offscreen rail controls. ResizeObserver guard.
- Theme: rapid toggles use desired state, outstanding view transition skipped, accessible dynamic label; pointer highlight coalesced, cleared on preference/visibility changes.
- Fallback: unsupported video codec tries next format; root economy-class updates reach fallback. Hero resize guards retain existing frame on material allocation errors.
- Optical map refresh skips unchanged dimensions, and distortion only enabled for fine-pointer desktop Chrome; native blur remains for Safari. No added third-party resource requests.
- Service destination pages: typography, artwork shadow, grid safety, focus, FAQ state and draft surfaces.
- Styling: chapter bevel, quieter diagram material, report paper, glass milestone plates, consistent motion durations, reduced-motion and narrow-screen overrides.

## Changed files
theme.js, interface.js, chooser.js, folio.js, styles/main.css, styles/service-page.css. Existing content, service pricing/claims, routing, legal pages, and server untouched. Source-only: generated CSS/SRI need canonical build.

## Tests and release
Run the entire stage 1/2 build and verification chain. Also run `node --check theme.js`, `node --check interface.js`, `node --check chooser.js`, `node --check folio.js`, `node --test test/folio-render.test.mjs test/motion-source.test.mjs test/motion-runtime.test.mjs`. Run the optional browser script in test/motion-browser.py after installing Python Playwright and its Chromium/WebKit browsers in a dev venv. The script uses a static preview and synthetic navigation only. No production deploy.

Compare main with this branch in Chromium and WebKit at 390x844 and 1440x900, normal/dark/reduced motion. Check:
- Hero poster/Canvas, no clipping, scrub, pause, resize and frame times.
- Each service chapter and diagram at arrival; no vanished paths or text; sticky rail doesn't cover target; manually interrupt smooth scrolling.
- Report rapid toggle, final state and exact 35,500 result; no invisible row after repeated clicks.
- Quiz forward/back/restart, edited MAX draft preserved, keyboard focus, rapid state transitions.
- Process signal follows natural scroll; static with reduced motion, no mobile scroll blocking.
- Menu, FAQ, checklist, copy, contact dialog and theme toggling. Physical iPhone test separate.
- Service pages and source generation, CSP/SRI and console. Capture normal and reduced-motion filmstrips using Impeccable when available. Run Taste gate and Web Design Guidelines/a11y audit. Profile before claiming any FPS or performance gain.

No browser run, FPS measurement, or final build has been verified by this commit.

### Additional hardening
- Native animation ownership marker prevents duplicate CSS entrances when WAAPI is available.
- Process signal interpolates between cached samples; no frame-time path geometry queries.
- Do not animate initial offscreen questionnaire setup.
- Added VM behavioral tests for rapid theme toggles, report animation replacement, reduced motion and hidden tabs.
