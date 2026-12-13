# Development skills and compatibility

Project is static HTML/CSS/JavaScript with a Node-based Lightning CSS build. These are development-agent tools, not website runtime dependencies. The installer records project-local skill-only setup; no browser, plugin hook, or Python package is installed by committing it.

| Tool | Upstream | Requirements / compatibility |
| --- | --- | --- |
| Taste | Leonxlnx/taste-skill | Node 22+ and Chrome/Chromium for browser gate; optional ffmpeg |
| UI/UX Pro Max | nextlevelbuilder/ui-ux-pro-max-skill | Python 3 for design search |
| Hallmark | Nutlope/hallmark | Node for theme and audit helpers; browser for visual verification |
| Open Design | sugarforever/open-design-skill | Node, Git, separate nexu-io/open-design catalogue checkout |
| Impeccable | pbakaus/impeccable | Node/npx for official installer; engine binary and Chrome/Edge for rendered scans; hook approval separately |
| Superpowers | obra/superpowers | Codex-compatible skill files; official plugin available in Codex marketplace |
| Agent Browser | vercel-labs/agent-browser | Matching CLI and Chrome for Testing, system browser libraries; Node/npm for npm install |
| Addy Osmani | addyosmani/agent-skills | Selected skills support existing stack; full plugin requires Codex CLI 0.122+ per upstream docs |
| Frontend Design | anthropics/skills | Markdown guidance; check upstream license |
| Web Design Guidelines | vercel-labs/agent-skills | Bundled references; no browser required for source audit |
| Webapp Testing | anthropics/skills | Python 3, Playwright and browser binaries; check upstream license |

## Setup

Review upstream code, licenses and versions before running the installer. Run from a development checkout with git, npm/npx and Python available. Prefer a supported Node version meeting all selected tools' requirements; source-building Agent Browser additionally needs Node 24+, pnpm 11+ and Rust (not needed for its published binary). The project-local installer uses upstream moving refs; for reproducibility review and pin revisions before unattended use. Do not run it in website deployment.

- Project-local skills: `bash scripts/install-design-skills.sh`. Confirm installed SKILL.md files and required references; restart Codex.
- Impeccable official alternative: `npx impeccable install --providers=codex --scope=project`. Review generated hooks and approve only if desired; `DO_NOT_TRACK=1` disables telemetry. Do not install a duplicate skill copy.
- Superpowers official alternative: install Superpowers in Codex Plugins marketplace. Do not keep duplicates of selected project-local skills.
- Addy Osmani full plugin alternative: `codex plugin marketplace add addyosmani/agent-skills`, then `codex plugin add agent-skills@agent-skills`. Do not duplicate the project-local subset.
- Agent Browser: install the reviewed CLI separately (upstream: `npm install -g agent-browser`), then `agent-browser install`; verify `agent-browser --version` and `agent-browser doctor`. Prefer isolated development environment.
- Python Playwright: use a development virtual environment, install reviewed Playwright release, then `python -m playwright install chromium webkit`. System dependencies may be needed on Linux. WebKit is not a physical iPhone test.
- Open Design: separately review and clone its catalogue if needed; avoid automatic updates mid-project.

Global installations belong to the user's Codex environment, not this GitHub repository. For future repos, reuse AGENTS.md routing principles and selectively install skills for their stack. Project-local installation is not proof of global configuration.

## Collision policy

Superpowers owns planning/debug/TDD; Addy Osmani supplies targeted specialist guidance. Frontend Design and Taste overlap; choose a visual lead, then use Hallmark/Impeccable as review passes. Web Design Guidelines is independent source review. Agent Browser handles exploratory checks; Playwright handles repeatable regressions. Use no competing browser tools for the same check unless corroboration is needed. Browser binaries, hooks and telemetry are not silently enabled by this repository.

## Verification status

Upstream repository structures, named skill paths and documented requirements were checked. No installation or runtime browser test was performed by the GitHub connector. Existing website dependencies and assets are unchanged. Installer commands require validation in the target Codex environment before claiming successful setup.
