from pathlib import Path
p=Path('styles/main.css');s=p.read_text()
a='textarea:focus,input:focus,select:focus {border-color:var(--blue)}'
assert s.count(a)==1
s=s.replace(a,'textarea:focus-visible,input:focus-visible,select:focus-visible {outline:3px solid var(--blue);outline-offset:3px}')
a='button:disabled {opacity:.55;cursor:not-allowed}'
assert s.count(a)==1
s=s.replace(a,'button:disabled {background:var(--glass-control-solid);color:var(--quiet);cursor:not-allowed}')
s+='''
/* State feedback is independent of hover and does not change hit geometry. */
@media screen and (hover:hover) and (pointer:fine){
 :is(.workflow-tabs button,.anatomy-options button,.clarity-options button):not(:disabled):hover{
  box-shadow:inset 0 0 0 2px var(--blue)
 }
}
@media screen {
 :is(button.btn,button.icon-btn,button.share-service,.workflow-tabs button,.anatomy-options button,.clarity-options button):disabled{
  background:var(--glass-control-solid);color:var(--quiet);cursor:not-allowed;opacity:1;
  box-shadow:none;filter:none;scale:none;transform:none
 }
}
'''
p.write_text(s)
p=Path('styles/pages.css');s=p.read_text();a='button:disabled {opacity:.55}'
assert s.count(a)==1
p.write_text(s.replace(a,'button:disabled {background:var(--glass-control-solid);color:var(--quiet);cursor:not-allowed}'))

p=Path('interface.js');s=p.read_text()
a="for (const tab of tabs) tab.addEventListener('click',e=>goToService(tab.dataset.pickWorkflow,e.detail===0));"
assert s.count(a)==1
s=s.replace(a,a+"""
// Keyboard focus on the scrollable mobile rail must stay inside its own viewport.
// No vertical scroll, no smooth animation, and never move the user's selection.
controls.addEventListener('focusin',event=>{
  const tab=event.target.closest?.('[data-pick-workflow]');
  if(!tab||desktop.matches)return;
  const rail=tab.parentElement;
  const reveal=()=>{
    if(document.activeElement!==tab||desktop.matches)return;
    const r=rail.getBoundingClientRect(),b=tab.getBoundingClientRect();
    const left=Math.max(0,r.left)+8,right=Math.min(innerWidth,r.right)-8;
    if(b.left<left||b.right>right){
      rail.scrollTo({left:rail.scrollLeft+(b.left+b.right-left-right)/2,behavior:'instant'});
    }
  };
  reveal();requestAnimationFrame(reveal);
});
""")
p.write_text(s)
