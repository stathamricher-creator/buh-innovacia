#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
npx skills add https://github.com/Leonxlnx/taste-skill --skill design-taste-frontend -a codex -y
npx skills add https://github.com/nextlevelbuilder/ui-ux-pro-max-skill --skill ui-ux-pro-max -a codex -y
npx skills add https://github.com/Nutlope/hallmark --skill hallmark -a codex -y
npx skills add https://github.com/sugarforever/open-design-skill --skill open-design -a codex -y
# Open Design catalogue checkout is separate; review upstream setup before cloning.
