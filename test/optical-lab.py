"""Isolated static composition review. No production files or network requests."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
url = (root / "docs/optical-lab/hero-compositions.html").as_uri()
out = root / ".optical-review"
out.mkdir(exist_ok=True)
results, failures = [], []
with sync_playwright() as pw:
    for engine in ("chromium", "webkit"):
        browser = getattr(pw, engine).launch()
        try:
            for width, height in ((1440,900),(1024,768),(820,1180),(768,1024),(390,844),(320,740)):
                for theme in ("light","dark"):
                    page = browser.new_page(viewport={"width":width,"height":height}, color_scheme=theme, device_scale_factor=1)
                    errors = []
                    page.on("pageerror", lambda e: errors.append(str(e)))
                    key = f"{engine}-{width}-{theme}"
                    try:
                        page.goto(url, wait_until="load")
                        page.locator("svg[role=img]").first.wait_for()
                        page.evaluate("document.fonts.ready")
                        data = page.evaluate("""() => {
                          const r = e => {const a=e.getBoundingClientRect();return {x:a.x,y:a.y,w:a.width,h:a.height}};
                          const ids=[...document.querySelectorAll('[id]')].map(e=>e.id);
                          return {width:innerWidth, scrollWidth:document.documentElement.scrollWidth,
                            uniqueIds:ids.length===new Set(ids).size,
                            concepts:[...document.querySelectorAll('section')].map(s=>({
                              id:s.id, box:r(s.querySelector('.concept')), copy:r(s.querySelector('.copy')),
                              svg:r(s.querySelector('svg')), title:r(s.querySelector('.headline')),
                              action:r(s.querySelector('.cta'))
                            }))};
                        }""")
                        if data["scrollWidth"] > width + 1 or not data["uniqueIds"] or len(data["concepts"]) != 3:
                            failures.append(f"{key}: overflow, duplicate id or missing composition")
                        for item in data["concepts"]:
                            for part in ("copy","svg","title","action"):
                                b=item[part]
                                if b["w"] <= 0 or b["h"] <= 0 or b["x"] < -1 or b["x"]+b["w"] > width+1:
                                    failures.append(f"{key} {item['id']}: {part} outside viewport or empty")
                            if width in (1440,390):
                                page.locator(f"#{item['id']} .concept").screenshot(path=str(out / f"{key}-{item['id']}.png"), animations="disabled")
                        if errors: failures.extend(f"{key}: {e}" for e in errors)
                        results.append({"engine":engine,"theme":theme,**data,"errors":errors})
                    except Exception as e:
                        failures.append(f"{key}: {e}")
                    finally:
                        page.close()
        finally:
            browser.close()
(out/"geometry.json").write_text(json.dumps({"results":results,"failures":failures},indent=2),encoding="utf-8")
if failures:
    raise SystemExit("\n".join(failures))
print(f"Verified {len(results)} viewport/theme/browser combinations; visual judgment still required.")
