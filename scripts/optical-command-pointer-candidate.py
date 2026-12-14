"""Candidate: reliable touch press feedback without blocking native activation."""
from pathlib import Path
p=Path('theme.js');s=p.read_text()
assert 'OI command press lifecycle' not in s
s+='''
// OI command press lifecycle: one delegated owner, no pointer capture or input delay.
(() => {
  const selector='.btn,.icon-btn,.share-service,.anatomy-options button,.workflow-tabs button,.clarity-options button';
  let active=null, pointer=null;
  function clear(){
    active?.removeAttribute('data-oi-pressed');
    active=null;pointer=null;
  }
  document.addEventListener('pointerdown',event=>{
    if(!event.isPrimary || event.button!==0) return;
    const target=event.target instanceof Element ? event.target.closest(selector) : null;
    clear();
    if(!target || target.matches(':disabled,[aria-disabled="true"]')) return;
    active=target;pointer=event.pointerId;active.setAttribute('data-oi-pressed','');
  },{capture:true,passive:true});
  for(const name of ['pointerup','pointercancel','lostpointercapture']){
    window.addEventListener(name,event=>{if(event.pointerId===pointer)clear()},{capture:true,passive:true});
  }
  window.addEventListener('blur',clear);
  window.addEventListener('pagehide',clear);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)clear()});
})();
'''
p.write_text(s)
p=Path('styles/main.css');s=p.read_text()
assert 'OI immediate pointer press' not in s
s+='''
/* OI immediate pointer press: visible even if touch does not synthesize :active.
   The focus outline stays independent. Never animate the reading-plane shadow. */
@media screen{
 :is(.btn,.icon-btn,.share-service,.anatomy-options button,.workflow-tabs button,.clarity-options button):focus-visible{scroll-margin-block:110px 18px}
 :is(.btn,.icon-btn,.share-service,.anatomy-options button,.workflow-tabs button,.clarity-options button)[data-oi-pressed]{
  box-shadow:inset 0 0 0 2px var(--blue)!important;
  border-color:var(--blue);
  transition:none
 }
}
@media screen and (prefers-reduced-motion:no-preference){
 :root:not(.economy) :is(.btn,.icon-btn,.share-service,.anatomy-options button,.workflow-tabs button,.clarity-options button)[data-oi-pressed]{
  scale:.985;transition:scale var(--living-press) var(--motion-ease)
 }
}
@media screen and (prefers-reduced-motion:reduce){
 :is(.btn,.icon-btn,.share-service,.anatomy-options button,.workflow-tabs button,.clarity-options button)[data-oi-pressed]{scale:none!important}
}
.economy [data-oi-pressed]{scale:none!important}
@media (forced-colors:active){
 [data-oi-pressed]{outline:2px solid Highlight;outline-offset:2px}
}
'''
p.write_text(s)
