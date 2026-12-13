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
