#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
npx skills add https://github.com/Leonxlnx/taste-skill --skill design-taste-frontend -a codex -y
npx skills add https://github.com/nextlevelbuilder/ui-ux-pro-max-skill --skill ui-ux-pro-max -a codex -y
npx skills add https://github.com/Nutlope/hallmark --skill hallmark -a codex -y
npx skills add https://github.com/sugarforever/open-design-skill --skill open-design -a codex -y
# Open Design catalogue checkout is separate; review upstream setup before cloning.

# Extended toolkit: project-local skill-only installs, no automatic plugin hooks.
# Review upstream source and licenses before running; use an isolated dev environment.
npx skills add https://github.com/pbakaus/impeccable --skill impeccable -a codex -y
npx skills add https://github.com/obra/superpowers --skill brainstorming --skill writing-plans --skill systematic-debugging --skill test-driven-development --skill requesting-code-review --skill verification-before-completion -a codex -y
npx skills add https://github.com/vercel-labs/agent-browser --skill agent-browser -a codex -y
npx skills add https://github.com/addyosmani/agent-skills --skill frontend-ui-engineering --skill accessibility-engineering --skill performance-optimization --skill security-and-hardening --skill code-review-and-quality -a codex -y
npx skills add https://github.com/anthropics/skills --skill frontend-design --skill webapp-testing -a codex -y
npx skills add https://github.com/vercel-labs/agent-skills --skill web-design-guidelines -a codex -y
# Browser CLI, Python Playwright, browser binaries, and official plugins are separate.
# See docs/development-skills.md. Do not run this script in production CI.
