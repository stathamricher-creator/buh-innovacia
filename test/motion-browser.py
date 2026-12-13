"""Optional static-preview regression/visual captures. Run from repository root
with Python Playwright and installed Chromium/WebKit, after canonical build.
No external site or customer data is used.
"""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from playwright.sync_api import sync_playwright

def clean_section(page, selector, filename):
    # Sticky navigation can obscure the middle of a tall element screenshot.
    # Keep header in full hero shots; remove only during isolated section capture.
    # CSSOM mutation does not add a CSP-blocked stylesheet.
    header=page.locator(".header-wrap").first
    tabs=page.locator("#workflowControl")
    if selector.startswith("[data-workflow"): tabs.evaluate("el=>el.style.visibility='hidden'")
    old=header.evaluate("el=>[el.style.getPropertyValue('visibility'),el.style.getPropertyPriority('visibility')]")
    header.evaluate("el=>el.style.setProperty('visibility','hidden','important')")
    try:
        page.locator(selector).screenshot(path=str(filename), animations="disabled")
    finally:
        if selector.startswith("[data-workflow"): tabs.evaluate("el=>el.style.removeProperty('visibility')")
        header.evaluate("(el,old)=>old[0]?el.style.setProperty('visibility',old[0],old[1]):el.style.removeProperty('visibility')",old)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / ".motion-review"
OUT.mkdir(exist_ok=True)
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/"
try:
    with sync_playwright() as p:
        for engine in ("chromium", "webkit"):
            browser = getattr(p, engine).launch()
            for width, height in ((390, 844), (1440, 900)):
                for color, motion in (("light", "no-preference"), ("dark", "no-preference"), ("light", "reduce")):
                    page = browser.new_page(viewport={"width":width,"height":height}, color_scheme=color, reduced_motion=motion, has_touch=width<500)
                    errors=[]
                    page.on("pageerror", lambda e: errors.append(str(e)))
                    page.goto(url, wait_until="load")
                    page.locator("#heroTitle").wait_for()
                    page.evaluate("document.fonts.ready")
                    hero_copy=page.locator(".hero-copy")
                    # The editorial copy now uses one finite frame clock rather than
                    # WAAPI. Validate the real computed pose, not just timeline flags.
                    entrance_state="el=>['h1','.lead','.actions'].map(selector=>{const node=el.querySelector(selector),s=getComputedStyle(node);return {selector,opacity:parseFloat(s.opacity),translate:s.translate,transform:s.transform,identity:s.transform==='none'||new DOMMatrixReadOnly(s.transform).isIdentity,inlineOpacity:node.style.getPropertyValue('opacity'),inlineTransform:node.style.getPropertyValue('transform')}})"
                    def settled(pose):
                        return all(s["opacity"]>=.99 and s["translate"] in ("none","0px","0px 0px") and s["identity"] and not s["inlineOpacity"] and not s["inlineTransform"] for s in pose)
                    pose=hero_copy.evaluate(entrance_state)
                    assert all(s["opacity"]>=.87 for s in pose), (engine,width,color,motion,pose)
                    if motion=="reduce":
                        assert hero_copy.get_attribute("data-entrance")=="settled"
                        assert settled(pose), (engine,width,color,motion,pose)
                    for _ in range(60):
                        pose=hero_copy.evaluate(entrance_state)
                        if hero_copy.get_attribute("data-entrance")=="settled" and settled(pose): break
                        page.wait_for_timeout(50)
                    assert hero_copy.get_attribute("data-entrance")=="settled" and settled(pose), (engine,width,color,motion,pose)
                    assert hero_copy.evaluate("el=>el.getAnimations({subtree:true}).filter(a=>a.id.startsWith('hero-entrance-')).length")==0
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2")
                    name=f"{engine}-{width}-{color}-{motion}"
                    scene=page.locator("#scene")
                    canvas=scene.locator(".folio")
                    canvas.wait_for(timeout=10000)
                    assert canvas.is_visible()
                    assert scene.locator(".prism").count()==0
                    if motion=="reduce":
                        assert scene.locator("#replay").is_hidden()
                        old=canvas.evaluate("el=>el.toDataURL()")
                        page.wait_for_timeout(140)
                        assert canvas.evaluate("el=>el.toDataURL()")==old
                    elif color=="light":
                        scene.scroll_into_view_if_needed()
                        pause=scene.locator("#replay")
                        pause.click()
                        assert pause.get_attribute("aria-label")=="Включить анимацию"
                        old=canvas.evaluate("el=>el.toDataURL()")
                        page.wait_for_timeout(140)
                        assert canvas.evaluate("el=>el.toDataURL()")==old
                        box=canvas.bounding_box()
                        x,y=box["x"]+box["width"]*.22,box["y"]+box["height"]*.5
                        samples={old}
                        for fraction in (.18,.37,.59):
                            page.mouse.move(x,y)
                            page.mouse.down()
                            page.mouse.move(x+box["width"]*fraction,y,steps=4)
                            page.mouse.up()
                            samples.add(canvas.evaluate("el=>el.toDataURL()"))
                        assert len(samples)>1, (name,"Canvas drag did not change frame")
                        pause.click()
                        page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
                    page.screenshot(path=str(OUT / (name+"-hero.png")), animations="disabled")
                    report=page.locator("#report")
                    button=page.locator("#sortPapers")
                    button.scroll_into_view_if_needed()
                    for i in range(5): button.click()
                    assert report.evaluate("el => el.classList.contains('sorted')")
                    assert report.locator(".summary-print").get_attribute("aria-hidden")=="false"
                    assert "35 500" in report.locator(".total").inner_text()
                    page.wait_for_timeout(450)
                    report.screenshot(path=str(OUT / (name+"-report.png")), animations="disabled")
                    button.click()
                    assert report.locator(".papers").get_attribute("aria-hidden")=="false"
                    anatomy=report.locator("#reportAnatomy")
                    for key in ("bank","slip","act"):
                        pick=anatomy.locator('[data-report-pick="'+key+'"]')
                        if width<500: pick.tap()
                        else:
                            pick.focus()
                            page.keyboard.press("Enter")
                        assert pick.get_attribute("aria-pressed")=="true"
                        assert anatomy.locator('[data-report-note="'+key+'"]').is_visible()
                        assert anatomy.locator("[data-report-note]:visible").count()==1
                        assert report.get_attribute("data-evidence")==key
                    button.click()
                    anatomy.locator('[data-report-pick="bank"]').click()
                    assert report.locator(".papers").get_attribute("aria-hidden")=="false"
                    assert report.get_attribute("data-evidence")=="bank"
                    clean_section(page,"#report",OUT / (name+"-report-anatomy.png"))
                    board=page.locator("#clarityBoard")
                    board.scroll_into_view_if_needed()
                    for key,minimum in (("gap","−20 000 ₽"),("early","40 000 ₽"),("later","40 000 ₽"),("gap","−20 000 ₽")):
                        pick=board.locator('[data-clarity-pick="'+key+'"]')
                        pick.click()
                        panel=board.locator('[data-clarity-panel="'+key+'"]')
                        assert panel.is_visible(), (name,key)
                        assert pick.get_attribute("aria-pressed")=="true"
                        assert minimum in panel.locator(".clarity-totals").inner_text()
                        assert "80 000 ₽" in panel.locator(".clarity-totals").inner_text()
                        assert board.locator("[data-clarity-panel]:visible").count()==1
                    clean_section(page,"#clarityBoard",OUT / (name+"-cashflow.png"))
                    assert page.locator(".finance-orbit-art").count()==1
                    page.locator(".finance-orbit-art").scroll_into_view_if_needed()
                    page.locator('[data-studio="board"][data-ready]').wait_for(state="attached",timeout=6000)
                    clean_section(page,".finance-orbit-art",OUT / (name+"-finance-object.png"))
                    page.locator("#formats").scroll_into_view_if_needed()
                    assert page.locator("#formats .format-art svg").count()==2
                    assert page.locator("#formats .format-art svg:visible").count()==2
                    assert page.evaluate("""() => [...document.querySelectorAll('#formats .formats-spread article')].every(e=>e.scrollWidth<=e.clientWidth+2)"""), name
                    clean_section(page,"#formats",OUT / (name+"-formats.png"))
                    delivery=page.locator("#deliverables")
                    delivery.scroll_into_view_if_needed()
                    assert delivery.locator(".delivery-list a").count()==5
                    assert delivery.locator(".optical-mini").count()==5
                    assert delivery.locator(".optical-mini").first.evaluate("el=>el.getBoundingClientRect().width>=44")
                    assert delivery.locator(".delivery-list small").first.evaluate("el=>parseFloat(getComputedStyle(el).fontSize)>=15")
                    assert page.locator("#heroTitle").evaluate("el=>getComputedStyle(el).fontFamily.includes('Golos')")
                    assert page.evaluate("document.fonts.check('16px Golos','Бухгалтерия')")
                    chapter_links=delivery.locator(".chapter-links a")
                    assert chapter_links.count()==3
                    for link in chapter_links.all():
                        assert link.locator(".chapter-arrow").count()==1
                        assert link.evaluate("el=>el.getBoundingClientRect().height>=44&&el.scrollWidth<=el.clientWidth+2")
                    clean_section(page,"#deliverables",OUT / (name+"-deliverables.png"))
                    quiz=page.locator("#quiz")
                    quiz.scroll_into_view_if_needed()
                    quiz.locator('input[name="answer"]').first.check()
                    quiz.locator("#quizNext").click()
                    assert "2" in quiz.locator("#stepCount").inner_text()
                    quiz.locator("#quizBack").click()
                    assert "1" in quiz.locator("#stepCount").inner_text()
                    assert quiz.locator('input[name="answer"]').first.is_checked()
                    for _ in range(3):
                        quiz.locator("#quizNext").click()
                        quiz.locator("#quizBack").click()
                    assert "1" in quiz.locator("#stepCount").inner_text()
                    assert quiz.locator('input[name="answer"]').first.is_checked()
                    for key in ("acc","hr","management","restore","reg"):
                        choice=page.locator('[data-pick-workflow="'+key+'"]')
                        if width<500:choice.tap()
                        else:
                            choice.focus()
                            page.keyboard.press("Enter")
                        from playwright.sync_api import expect
                        expect(page.locator('[data-pick-workflow="'+key+'"]')).to_have_attribute("aria-pressed","true")
                        page.wait_for_timeout(600 if motion=="no-preference" else 60)
                        art=page.locator('[data-workflow="'+key+'"] .chapter-cover')
                        art.scroll_into_view_if_needed()
                        art.locator('[data-product="'+key+'"]').wait_for(state="attached",timeout=6000)
                        if color=="light" and motion=="no-preference":
                            clean_section(page,'[data-workflow="'+key+'"] .chapter-cover',OUT / (name+"-product-"+key+".png"))
                    faq=page.locator("#faq details").first
                    if faq.count():
                        summary=faq.locator("summary")
                        for _ in range(3):
                            if width<500:summary.tap()
                            else:summary.click()
                        assert summary.is_visible()
                    page.locator("#advantages").scroll_into_view_if_needed()
                    page.wait_for_timeout(250)
                    clean_section(page,"#advantages",OUT / (name+"-process.png"))
                    page.locator(".studio-calendar").scroll_into_view_if_needed()
                    page.locator('[data-studio="dates"][data-ready]').wait_for(state="attached",timeout=6000)
                    if motion=="reduce":
                        assert not page.locator(".turn-strip").count()
                    elif not page.evaluate("document.documentElement.classList.contains('economy')"):
                        page.locator(".studio-calendar .turn-strip").wait_for(state="attached",timeout=6000)
                    clean_section(page,".studio-calendar",OUT / (name+"-calendar-object.png"))
                    if motion=="reduce":
                        assert page.locator("#replay").is_hidden()
                    assert not errors, (name, errors)
                    for slug in ("buhgalterskoe-obsluzhivanie.html","kadrovoe-obsluzhivanie.html","upravlencheskiy-uchet.html","vosstanovlenie-ucheta.html","registraciya-ooo-ip.html"):
                        page.goto(url+slug, wait_until="load")
                        page.locator("#serviceTitle").wait_for()
                        page.locator(".service-object[data-product]").wait_for(state="attached",timeout=6000)
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), (name, slug)
                        assert page.locator(".service-outcome").count()==1
                        assert page.locator(".service-neighbors li a").count()==4
                        assert page.locator(".related-overview").get_attribute("href")=="./#deliverables"
                        page.screenshot(path=str(OUT / (name+"-"+slug.removesuffix(".html")+".png")), full_page=True, animations="disabled")
                    assert not errors, (name, errors)
                    page.close()
            # DPR 3 mobile and DPR 2 desktop: verify high-density source selection.
            for width,dpr in ((390,3),(1440,2)):
                page=browser.new_page(viewport={"width":width,"height":900},device_scale_factor=dpr,has_touch=width<500,reduced_motion="reduce")
                for slug in ("buhgalterskoe-obsluzhivanie.html","kadrovoe-obsluzhivanie.html","upravlencheskiy-uchet.html","vosstanovlenie-ucheta.html","registraciya-ooo-ip.html"):
                    page.goto(url+slug,wait_until="load")
                    art=page.locator(".service-object")
                    art.wait_for()
                    art.scroll_into_view_if_needed()
                    from playwright.sync_api import expect
                    expect(art).to_have_attribute("data-product-resolution","960",timeout=10000)
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), (engine,width,slug)
                    art.screenshot(path=str(OUT / f"{engine}-{width}-retina-{slug.removesuffix('.html')}.png"))
                page.close()
            # Additional narrow/tablet and no-JS checks for the new chapters.
            for width in (320,768):
                page=browser.new_page(viewport={"width":width,"height":900}, has_touch=True, reduced_motion="reduce")
                page.goto(url,wait_until="load")
                board=page.locator("#clarityBoard")
                board.scroll_into_view_if_needed()
                assert board.locator("[data-clarity-panel]:visible").count()==1
                board.locator('[data-clarity-pick="early"]').focus()
                page.keyboard.press("Enter")
                assert board.locator("#clarity-early").is_visible()
                assert page.evaluate("""() => [...document.querySelectorAll('.clarity-board,.clarity-totals,.clarity-balances,.formats-spread article,.delivery-list,.delivery-list a')].filter(e=>e.getClientRects().length).every(e=>e.scrollWidth<=e.clientWidth+2)"""), (engine,width)
                board.screenshot(path=str(OUT / f"{engine}-{width}-cashflow.png"),animations="disabled")
                page.close()
            page=browser.new_page(viewport={"width":390,"height":844},java_script_enabled=False)
            page.goto(url,wait_until="load")
            assert page.locator(".clarity-options").is_hidden()
            assert page.locator("#reportAnatomy .anatomy-options").is_hidden()
            assert page.locator("#reportAnatomy [data-report-note]:visible").count()==3
            assert page.locator("[data-clarity-panel]:visible").count()==3
            assert page.locator("#formats a").count()==2
            assert page.locator("#deliverables .delivery-list a:visible").count()==5
            page.close()
            browser.close()
finally:
    server.shutdown()
    server.server_close()
