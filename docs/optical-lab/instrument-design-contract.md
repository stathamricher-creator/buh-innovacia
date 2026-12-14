# Optical Intelligence 3.0 — design contract, instrument direction
Date 14.12.2026. Selected art direction after A04/A05 review; final hero execution not accepted. Scope A01–A06, B01–B09, C01–C06; source master plan v1.2. Production 2.0 remains untouched.

## Architecture and hierarchy
One recognizable financial instrument, not generic floating cards. Source documents occupy the left/back plane, ledger and rising data columns lead the eye, verification anchors the front-right edge. The report is illustrative, never a claim about a real client's financial results. Desktop and mobile have separately authored proportions, spacing and camera (not cropped or scaled copies). Use the same content, CTA, frame and background for comparative judgments against 2.0. Preserve original 19-layer Canvas and poster until replacement demonstrably wins.

| Chapter | Lead visual | Quiet plane |
|---|---|---|
| Hero | Optical instrument, ascending columns, anchored seal | Existing h1, lead, two CTAs |
| Services | Five differentiated 3D service objects | Scope and workflow copy |
| Report and anatomy | Primary evidence to summary | Real sample numbers and source labels |
| Cash flow | Interactive payment calendar | Scenario controls and accessible values |
| Route | Client progress nodes | Stages, natural scrolling |
| Results and formats | Report, distinct delivery formats | CTA and concrete service outcome |
| About, FAQ, legal, contacts | Brand and navigational marks only | Reading and actions |

## Token decisions
Source of truth remains styles/tokens.css and integrated styles/main.css/service-page.css. Use existing paper/sheet/ink/quiet/blue tokens: light #f6f9ff/#fcfdff/#0a1d40/#364e70/#074dc5; dark #081229/#14284d/#f1f7ff/#c3d6ef/#a4d3ff. Golos variable local font, integrated 670/630/610/445 weight roles, display tracking -.035em, section -.027em, reading leading 1.62. Existing 8px unit; gutter clamp(22px,6.6vw,114px); section clamp(64px,6.6vw,104px); curve 28px, control 16px. Existing page container is authoritative, no competing grid. Controls minimum 44 CSS px, primary hero actions target 48. Quiet optical frame, visible focus, two themes, solid reading plane. Status green only for actual status/illustrative verification. No global blur on art, no untested removal of effects.

## Material requirements
Native source: scripts/render-optics.py common studio, scripts/render-optical-v3.py exploratory scenes, scripts/render-optical-hero-instrument.py separately authored pilots. Blender 4.3.2, Cycles, transparent RGBA, AgX Very High Contrast, exposure -.72 from common studio. Common six area lights Main silk/Rake/Edge/Top/Bounce/Floor and striped world. Record actual node values from saved .blend rather than presume intended values; inspect normals, manifold geometry, bevels, scale, alpha bounds, and possible intersections. Intentional laminated contact is distinct from unintended interpenetration. The current materials' names do not prove physical absorption, brushing or embossing; audit actual node graph, visible rendering, and correct missing properties.
- Optical crystal: neutral transmission, IOR 1.45–1.52, fine polished edges, low roughness.
- Satin: distinguish material thickness and diffuse transmission; preserve opaque print contrast.
- Paper: matte, clean linework, subtle relief; no fake client data.
- Metal: satin aluminium, controlled highlight, no excessive mirror glare.
- Enamel: sapphire chassis and cool-blue columns; opaque porcelain check.

## Storyboard acceptance
Frame 1: coherent ready-to-work silhouette, separate source documents. Phase 2: documents align with ledger, report emerges, columns grow in ascending order. Phase 3: verification settles into chassis; no object exits safe bounds. Final pose is stable, no unnecessary loop. A distinct mobile composition must keep CTA and graphic legible. Validate actual motion, not only still frames. Use independently approved native pilot geometry, then render the full sequence. Reduced motion/no-JS gets final poster; preserve current fallback and lifecycle; no scroll-jacking. Timing and transport selected after comparison; 60 FPS remains a measured target, not a promise.

## Gates and evidence
A01/A02: inventory and compare 2.0 and integrated candidate on all eight public pages, viewport/theme/engine captures and layout geometry. A04/A06: compare original SVG concepts and real native instrument in actual page context with identical copy/CTA; compare internal service scene too. A05: selected studio-derived instrument, see composition-decision.md for authenticated comparison, decision and detailed constraints; final production visual/motion acceptance separate.
B01–B09: pinned transitive input hashes, actual native source audit, visual contact sheets, material cards and geometry report. Broad phase intersection warnings require inspection, not blanket pass. C01–C06: accepted desktop/mobile composition, contrast and storyboard before full production animation. All 20 stay open or partial until evidence supports closure. No production change, no intermediate release.
