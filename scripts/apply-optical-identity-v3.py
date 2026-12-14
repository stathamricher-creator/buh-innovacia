"""Apply shared token and compact icon refinement in an isolated CI checkout.
No changes to hero, financial calculations, JS or business content.
"""
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
def read(n):return (root/n).read_text(encoding='utf-8')
def write(n,s):(root/n).write_text(s.rstrip()+'\n',encoding='utf-8')
main=read('styles/main.css'); service=read('styles/service-page.css'); prototype=read('styles/optical-v3.css')
start=prototype.index(':root{'); end=prototype.index('@media screen{')
tokens=prototype[start:end].strip()
for name,source in [('styles/main.css',main),('styles/service-page.css',service)]:
    assert source.count(tokens)==1,name
    source=source.replace(tokens,'/* Shared Optical 3 semantic tokens are defined in styles/tokens.css. */',1)
    write(name,source)
t=read('styles/tokens.css');assert '--oi-display-weight:' not in t
write('styles/tokens.css',t+'\n/* Optical Intelligence 3 shared semantic material and typography roles. */\n'+tokens+'''
:root{
 --oi-icon-sm:24px;--oi-icon-md:32px;--oi-icon-lg:48px;
 --oi-focus:var(--blue);--oi-reading-line:var(--oi-body-leading);
 --oi-chrome-keyline:var(--glass-edge);
}
''')
p=read('scripts/marks.mjs')
needle="import { opticalDefs, opticalObject } from './ledger-art.mjs';"
assert p.count(needle)==1 and "if (role==='tab')" not in p
write('scripts/marks.mjs',p.replace(needle,needle+"\nimport { compactServiceIcon } from './optical-micro-icons.mjs';").replace("export function mark(key,role) {","export function mark(key,role) {\n  if (role==='tab') return compactServiceIcon(key,'tab');",1))
write('scripts/result-icons.mjs',"// Shared compact optical family for service results and navigation.\nexport { resultIcon } from './optical-micro-icons.mjs';")
# Native compact SVGs have their own 36-unit grid. Never substitute 204-unit
# legacy atlas layers into them. Legacy row and page artwork remain unchanged.
js=read('theme.js')
old="const rail=document.getElementById('workflowControl');\n    if(rail){"
new="const rail=document.getElementById('workflowControl');\n    if(rail?.querySelector('.service-icon:not(.oi-micro)')){"
assert js.count(old)==1
js=js.replace(old,new,1)
old="button.querySelector('.service-icon')?.replaceChildren(tile(img.src,5,pos))"
new="button.querySelector('.service-icon:not(.oi-micro)')?.replaceChildren(tile(img.src,5,pos))"
assert js.count(old)==1
write('theme.js',js.replace(old,new,1))
# Deliberately keep full-size row art and the original logo image. Refine the
# optical logo setting and navigation, not the registered brand artwork.
write('styles/main.css',read('styles/main.css')+'''
/* Optical 3 identity and controls: native brand artwork, unified compact marks. */
@media screen{
 .topbar .brand{gap:8px;letter-spacing:-.036em;font-weight:650}
 .topbar .brand .sign{flex:none;object-fit:contain;filter:none}
 .topbar .nav a{position:relative;text-underline-offset:5px;text-decoration-thickness:1.5px}
 .topbar .nav a[aria-current]{text-decoration:underline}
 .topbar :is(a,button):focus-visible{outline:2px solid var(--oi-focus);outline-offset:3px}
 .home-page .workflow-tabs .oi-micro{width:var(--oi-icon-lg);height:var(--oi-icon-lg);flex:none;filter:none;transform:none}
 .home-page .workflow-tabs button:hover .oi-micro{transform:none}
 .oi-micro{overflow:hidden}
 .home-page :is(.eyebrow,.work-guide-result>strong,.clarity-totals strong,.step-index),.service-page :is(.eyebrow,.service-marker){letter-spacing:.015em}
 .home-page :is(.clarity-balances dd,.clarity-totals strong,.step-index),.service-page .service-map{font-variant-numeric:tabular-nums}
}
@media screen and (max-width:760px){
 .topbar .brand{gap:5px}
 .home-page .workflow-tabs .oi-micro{width:var(--oi-icon-md);height:var(--oi-icon-md)}
}
@media screen and (max-width:360px){
 .home-page .workflow-tabs .oi-micro{width:var(--oi-icon-sm);height:var(--oi-icon-sm)}
}
@media screen and (forced-colors:none){
 .topbar .brand .sign{border-radius:8px;box-shadow:0 0 0 1px var(--oi-chrome-keyline),var(--oi-contact)}
 .home-page .workflow-tabs button[aria-pressed=true] .oi-micro{filter:none}
}
@media screen and (prefers-reduced-transparency:reduce){
 .topbar,.menu-pop,.home-page .formats-spread .format-specific,.service-page .object-stage{background:var(--sheet);backdrop-filter:none;-webkit-backdrop-filter:none}
 .home-page .demo .report,.service-page .service-map .scheme{background:var(--sheet);box-shadow:none;backdrop-filter:none;-webkit-backdrop-filter:none}
}
@media (forced-colors:active){
 .topbar .brand .sign,.oi-micro{filter:none;box-shadow:none}
 .topbar :is(a,button):focus-visible{outline:2px solid Highlight}
 .service-page .object-stage,.home-page .delivery-stage,.home-page .formats-spread .format-specific{background:Canvas;border:1px solid CanvasText;box-shadow:none}
}
''')
print('Shared semantic tokens, compact marks, logo/navigation and fallback refinements applied.')
