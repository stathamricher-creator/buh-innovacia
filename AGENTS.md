# Design engineering rules

For all frontend design, redesign, UI/UX, animation and visual QA tasks, use these upstream skills:
- UI/UX Pro Max: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill — design system, accessibility, responsive UX.
- Taste Skill (design-taste-frontend): https://github.com/Leonxlnx/taste-skill — art direction, composition, typography and visual quality.
- Open Design: https://github.com/nexu-io/open-design — curated brand design systems and templates; Codex companion https://github.com/sugarforever/open-design-skill. Use for design-system research and reference selection; preserve existing brand tokens unless the user approves a new identity.
- Hallmark: https://github.com/Nutlope/hallmark — distinctive visual identity and final design critique.

Read the actual installed SKILL.md and its relevant references before implementation. If missing, use the reviewed installation commands in scripts/install-design-skills.sh in a Codex environment with network access; if unavailable, disclose this, do not claim the skill was loaded. Treat upstream code as third-party dependencies; review scripts before executing, avoid credentials and unnecessary permissions.

## Project-specific priorities
Preserve the professional identity of БУХ-ИННОВАЦИЯ, Russian copy, functional links, SEO, CSP, theme switching and existing working features. Use restrained premium liquid glass, clear typography, high contrast, purposeful animation and a consistent visual language rather than generic gradients, gratuitous cards or excessive effects. Prioritize iOS Safari, reduced-motion support and graceful fallbacks. Verify mobile and desktop layouts in a real browser, including animations and navigation. Do not claim 60 FPS without measurement. Do not invent testimonials or business facts. Keep design changes separate from dependency installation; inspect diffs before publishing.

Use Open Design when selecting references or a design system; apply UI/UX Pro Max for system and usability, Taste for visual direction, then Hallmark for final critique. Do not copy third-party brand identity wholesale. Open Design's local catalogue requires a separately approved checkout; do not claim its runtime is installed until verified. Resolve conflicts in favor of accessibility, performance and the actual business goal. Report which skills were read, what changed and what was tested.

## Extended development toolkit (persistent, task-routed)
Use these upstream tools on relevant tasks, not all at once. Read the actual skill and applicable references before using it. If only upstream guidance is available, state that distinction.
- Impeccable (https://github.com/pbakaus/impeccable): visual polish and detector after implementation. Prefer project-local skill-only installation; inspect and explicitly approve hooks separately, disable telemetry where possible.
- Superpowers (https://github.com/obra/superpowers): primary engineering workflow for planning, systematic debugging, test-driven development where useful, code review and verification. Use official Codex plugin when available; do not install duplicate plugin and project skill copies.
- Agent Browser (https://github.com/vercel-labs/agent-browser): interactive browser exploration, screenshots, console and interaction checks; its skill requires the matching CLI and browser binary. Prefer a local test server, synthetic test data and isolated browser sessions.
- Addy Osmani Agent Skills (https://github.com/addyosmani/agent-skills): targeted frontend engineering, accessibility, performance, security and code quality. Superpowers owns general planning/debug/TDD; do not load duplicate TDD or competing meta-routers. Prefer targeted skill copies OR the official full plugin, not both.
- Frontend Design (https://github.com/anthropics/skills/tree/main/skills/frontend-design): alternate art direction and critique; use alongside Taste only where it adds specific value. Respect its license.
- Web Design Guidelines (https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines): independent accessibility and interface audit using its bundled pinned guidelines.
- Webapp Testing (https://github.com/anthropics/skills/tree/main/skills/webapp-testing): repeatable Python Playwright tests against local preview; use Chromium and WebKit where supported. Respect its license.

### Routing and release gates
1. For a meaningful change, define acceptance criteria and use Superpowers for the engineering workflow. For small changes use a proportionate checklist.
2. For visual changes, choose a single art direction (Open Design references, Taste, or Frontend Design), build a consistent system with UI/UX Pro Max, and retain project identity. Hallmark and Impeccable are critique/polish passes, not independent redesigns. Resolve disagreements in favor of the approved brief, accessibility and performance.
3. For implementation, load the relevant Addy Osmani specialist skill only. Preserve existing HTML/CSS/JS architecture, CSP, integrity hashes, SEO, contacts, and theme functionality. Do not migrate to React or add client runtime packages just to satisfy a skill.
4. Review with Web Design Guidelines and relevant quality/security skills. Run existing checks; use Agent Browser for exploratory visual QA and Webapp Testing for reproducible functional regression tests. Verify desktop and mobile layouts, keyboard/focus, dark/light themes, reduced motion, console errors and links; use WebKit for Safari approximation and distinguish it from physical iPhone testing. Never claim measured FPS or passed checks without evidence.
5. Keep development tools out of production assets and dependencies. Install only reviewed versions in an isolated development environment; do not execute remote scripts, hooks or package installers automatically during website deployment. Never send secrets or real customer data to third-party tools. Report missing runtimes, failed checks and unverified deployment explicitly.

See docs/development-skills.md for prerequisites, installation options and collision handling. These rules apply to this repository; global Codex configuration and future repositories need their own setup.
