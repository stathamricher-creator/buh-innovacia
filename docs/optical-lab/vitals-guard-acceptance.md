# S22 — laboratory regression gate and public field-data availability
Source c050049c308e3b60f440c9593be277ea3119d27a. CI: .github/workflows/optical-lab-vitals.yml, test/optical-vitals-guard.py, docs/optical-lab/vitals-budgets.json. New measurements use three cold repeats per size/theme/engine and a consistent bounded LCP observer wait. Gate rejects missing or duplicate contexts, invalid values, incomplete supported metrics, maximum lab budget overruns (LCP 2500ms, CLS .1, interaction proxy 200ms), and median regressions above reference + max(15%,50ms or .01 CLS). These are project lab guard thresholds, not field percentile compliance. Unsupported WebKit CLS explicit, never filled with zero. Historical reference runtime 67e270b6, one recovered sample with different observation window identified.
Acceptance evidence run 49235356446 success, artifact 16725804649 SHA256 c7e9c90f2fa45f2b2d221fcc60a1485015838bd12ec8e5e3e6239c32462af2fc independently verified. All three raw source report archives authenticated. Exact 24-context replay returns code2 / FAIL on six known absolute violations:
| Group | LCP ms over 2500 | Interaction proxy ms over 200 |
|---|---:|---:|
| WebKit 390 light | 7641 | 768 |
| WebKit 390 dark | — | 320 |
| WebKit 1440 light | 2978 | 280 |
| WebKit 1440 dark | — | 208 |
Chromium-only positive control 12 contexts PASS-LAB-ONLY, no violations. Four WebKit CLS groups unsupported. The evidence workflow is green because it correctly observes rejection; actual candidate performance is NOT green. Normal future workflow runs guard directly with nonzero status on violations. New full laboratory run 49235356338 is pending; investigate actual WebKit delays under J05/J07/S19. 
Public field data check at 2026-12-14T07:27:49.409395Z, Google PageSpeed Insights v5 for canonical https://stathamricher-creator.github.io/buh-innovacia/, both mobile and desktop returned HTTP 429. No field results retrieved, so neither field compliance nor absence of CrUX data is claimed. No user tracking, analytics or RUM collection added. Compare field p75 if legitimately available later. Physical iPhone still not tested. No production modification.
