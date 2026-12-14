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
