# J06 — laboratory Web Vitals report (not field acceptance)
Date 14.12.2026. Runtime commit 67e270b6806b9773bba662bdc868af559c42fae1. No source modification during measurement. Playwright 1.57.0, fresh local browser context, unthrottled Ubuntu CI, network external blocked, eight real service/financial control interactions. 390×844 DPR3 / 1440×900 DPR1, light/dark, three nominal repeats. No analytics, no collection of actual user information.

## Field objectives
LCP ≤2500ms, CLS ≤0.10, INP ≤200ms at field p75 when real data exists. Field CrUX/RUM was not accessed or measured for this report, so no field compliance claim. Real INP is not calculated from eight scripted interactions; reported maximum observed interaction duration groups Event Timing entries by interaction ID. CLS uses max session-window sum excluding recent input, where supported. RAF scheduling intervals are not physical FPS; 60FPS is a design target only. No physical iPhone test.

## Authenticated evidence
- 49233810393 Chromium job success, 12 valid contexts: artifact 16725489068 SHA256 6a69f760a983a9d253d3a12f171fdb48208ce21b63ba9cd9c5c52ccebfb2bbf1.
- Same run WebKit job failure: 11 valid contexts, missing initial LCP at 390 light rep1; artifact 16726901368 SHA256 1d8c0c0eca38331472d3f5b8014e2dfb6e02e055c905ad4fee16478ddd1990ef.
- Recovery 49234592066 success, same exact runtime SHA; artifact 16726881952 SHA256 6c2e57a8b3a1a0a0f8ba5fe598bf79324ea4078395e9efa3e0981d074de446e9; recovered LCP 7641ms, max interaction 768ms. The recovery waits up to 10 seconds for an LCP event after original 2 seconds; this is a protocol difference, not a fully homogeneous repeated group. Original failure is preserved. All archives independently hash checked, JSON raw observations read. Total 24 valid contexts; recovery not silently substituted as an identical measurement.

## Observations
Values median / maximum across three observations; milliseconds except CLS. WebKit 26.0 does not expose layout-shift in these contexts.
| Engine | Width/theme | LCP | CLS | Max observed interaction |
|---|---|---:|---:|---:|
| Chromium | 390 light | 192 / 212 | 0 / 0 | 72 / 72 |
| Chromium | 390 dark | 148 / 152 | 0 / 0 | 72 / 72 |
| Chromium | 1440 light | 188 / 196 | .01428 / .01428 | 56 / 56 |
| Chromium | 1440 dark | 184 / 188 | .01429 / .01429 | 40 / 48 |
| WebKit | 390 light (recovery included) | 1306 / 7641 | unavailable | 320 / 768 |
| WebKit | 390 dark | 1107 / 1293 | unavailable | 176 / 320 |
| WebKit | 1440 light | 1097 / 2978 | unavailable | 192 / 280 |
| WebKit | 1440 dark | 1088 / 1358 | unavailable | 200 / 208 |

Chromium ranges: LCP 144–212ms, CLS 0–.01428951, observed interaction max 40–72ms. WebKit: LCP 976–7641ms, observed interaction max 40–768ms; max individual event 776ms. WebKit light mobile LCP outlier and multiple interaction observations exceed numerical field goals even in unthrottled lab. Do not equate thresholds to field pass/fail; these are actionable laboratory signals. Need targeted timing and filter/lifecycle experiment before J05/J07/S19 acceptance; S22 requires repeatable guard and field comparison when available. J06 completes explicit targets and separate evidence report, not meeting the performance budgets. Final scene integration and final head rerun mandatory. No production modification.
