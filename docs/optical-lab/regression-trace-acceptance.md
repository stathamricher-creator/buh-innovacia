# S21 — authenticated paired diagnostic trace analysis
14.12.2026. Run 49226339684, both jobs success. Exact baseline db3ac17f91a7028d2d6d2e296a993584bd930f0a and trace candidate 8aacb138725d94fc654d322469713d579ab9a5de; this is a historical diagnostic snapshot, not final-head performance.
- Chromium archive 16723216369 SHA256 f1dcdb2d7c2a0019ce7a4ed6f15cb513db38bdee27689e6cc17438e8014f521d.
- WebKit archive 16723071716 SHA256 77d6b1696e3b7bdd500c83b1cc3943dc0cf377d066f11133792548a4f0cf47f4.
Both archives independently SHA verified; all 16 raw reports read, all eight CDP gzip traces parsed, all eight WebKit Playwright traces opened; 20 actual service click entries inspected. Two repeats per variant, desktop 1440 light hero and mobile 390 DPR3 dark services. External blocked, CI unthrottled, reversed order on second repeat. No runtime errors.
## Median of two diagnostic observations (not benchmarks)
| Chromium metric | Hero baseline→candidate | Services baseline→candidate |
|---|---:|---:|
| Renderer main RunTask >50ms total | 202.42→175.47 ms | 145.28→156.69 ms |
| Renderer main max RunTask | 112.46→103.04 ms | 82.53→89.35 ms |
| Layout inclusive | 117.25→89.65 ms | 87.79→85.68 ms |
| Paint inclusive | 9.06→8.37 ms | 50.52→55.04 ms |
| RasterTask inclusive | 168.86→172.69 ms | 122.73→134.53 ms |
| Decode Image inclusive | 31.05→30.54 ms | 89.64→105.92 ms |
| EvaluateScript inclusive | 120.20→108.89 ms | 135.99→124.93 ms |
| MajorGC inclusive | 1.51→1.27 ms | 0→0 ms |
| MinorGC inclusive | 2.15→2.36 ms | 2.32→2.29 ms |
| Resource transfer bytes | 605787→534857 | 855871→882693 |
Main tasks selected via trace metadata thread_name=CrRendererMain, not all browser threads. Inclusive event durations overlap; raster/decode may occur off main thread, never add inclusive rows into a total CPU cost. Median count of long main tasks hero 2.5→2, services 2→2; raw counts 2/3→2/2 and 2/2→2/2.
| WebKit metric | Hero baseline→candidate | Services baseline→candidate |
|---|---:|---:|
| Resource transfer bytes | 524243→492285 | 740533→708575 |
| LCP observation | 3412.5→1266 ms | 2248.5→1639 ms |
| Max observed Event Timing duration | unavailable | 484→320 ms |
WebKit service click automation trace median results vary by action; restore click 254.4/218.2→492.5/465.5ms, registration 481.9/475.0→563.3/597.9ms, HR 1698.5/582.6→1183.0/584.5ms. Driver elapsed includes actionability, scrolling, dispatch, not INP. WebKit supports Event Timing but not longtask/layout-shift in this run; Playwright interaction trace is not native Web Inspector main-thread CPU profile. No invented Safari CPU timing.
## Allocation estimate
In all paired contexts intrinsic loaded DOM image RGBA estimate 2,566,656 bytes; canvas backing buffers hero 1,601,732 and services 2,373,160 bytes. Not measured GPU memory; CSS atlases, video, intermediate surfaces and browser caches excluded. Waterfalls retained in raw JSON. Actual allocations may differ.
## Interpretation and next gate
The previously reported WebKit RAF regression (services p95 77→101ms, hero long-frame share 18.8→34.7%) is not consistently reproduced by this differently instrumented pass. Chromium services show modest extra decode/raster/paint cost but no proof of WebKit cause. Candidate hero transfer and main layout improved in Chromium, ruling out a blanket assertion that heavier downloads caused the prior hero result. WebKit restore and registration action durations are worth isolating. Next experiment: compare current canonical head against baseline and candidate with service/hero behavior held constant; separately disable only the costly optical filter in disposable candidates, compare repeated RAF distributions and traces, keep visual output; retain changes only if improvement robust. No production modification; J05/J07/S19 and final QA not closed by this report. Physical iPhone/actual GPU allocations unavailable.
