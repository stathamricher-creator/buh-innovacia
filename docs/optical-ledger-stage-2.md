# Stage 2 — Optical Ledger / hero motion
Base: cc9f14678d060d528473a33c40fb3898113ca0e5

## Implemented source changes
1. Keep the existing 19-sheet silhouette and blue/navy/lime materials.
2. Build material textures at initialization rather than in every animation frame.
3. Two alternating cobalt glass face variants.
4. Dedicated lime accent material.
5. Dedicated pearl-white report surface.
6. Separate blue and lime thickness/edge materials.
7. Rounded polished outer bevel.
8. Inner engraved rim.
9. Controlled face reflection with restrained opacity.
10. Engraved document grid.
11. Variation in document row lengths.
12. More realistic accounting sheet header hierarchy.
13. Chart guides and axis baseline.
14. Six coordinated bar shades.
15. Fine chart bar highlights.
16. Real screen-space edge thickness under rotation.
17. Calmer sheet spread and orthographic tilt.
18. Grounded, cached contact shadow.
19. Remove duplicate CSS shadow on interactive Canvas.
20. Reduce shadow opacity in dark mode.
21. Distinct opening fan phase.
22. Slower synchronized document alignment.
23. Chart growth after consolidation.
24. Seal revealed after report completion.
25. Progressive checkmark stroke.
26. Single short highlight during the seal phase.
27. Settled hold to read the completed report.
28. Return to the exact opening animation state.
29. Stop redraw for unchanged frame state.
30. Two cached texture resolution tiers.
31. Desktop and coarse-pointer backing buffer caps.
32. Do not hide the original poster until the first frame renders.
33. Reduced-motion / save-data show a completed still report.
34. Track scene visibility with a threshold.
35. Resync on theme, visibility and page restoration.
36. Responsive pointer scrubbing over the full timeline.
37. Preserve vertical gestures and handle pointer cancellation.
38. Keep the accessible pause action and keyboard focus.
39. No new runtime libraries or media requests.
40. Keep the original video and sprite fallback intact.

## Verification required
- This is Canvas 2.5D, not a Blender/PBR ray-traced render. No physical glass simulation is claimed.
- Texture caching trades repeated drawing commands for memory and drawImage operations; measure on target devices. Verify pixel sharpness at both texture tiers and compare heap/graphics memory and frame times with stage 1. Reduce cache tier / backing cap if necessary.
- Check every phase at 390px mobile and 1440px desktop, both themes, with screenshots or a filmstrip. Ensure the entire stack fits, layers are distinct, chart is readable, no flicker or clipping.
- Check exact loop seam, reduced-motion still, playback control, touch scrolling, pointer cancellation, tab visibility, theme switch, resize, and fallback with disabled GSAP / unavailable Canvas.
- Run node --check folio.js, node --test test/folio-render.test.mjs and all existing checks after canonical CSS build and asset stamping. Mock tests do not measure real rendering.
- Run Impeccable motion-capture, Taste gate and Playwright WebKit / Chromium when installed. No claim of visual approval or FPS until measured.
- Main untouched. Build CSS, refresh assets/SRI, regenerate service pages and complete the original handoff before publishing.
