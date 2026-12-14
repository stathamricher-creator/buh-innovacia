from pathlib import Path
p=Path('index.html');s=p.read_text()
pairs=[('<svg viewBox="0 0 24 24" id="themeIcon">','<svg viewBox="0 0 24 24" id="themeIcon" aria-hidden="true" focusable="false">'),('<button class="icon-btn mobile-menu" id="menu" aria-label="Открыть меню" aria-expanded="false" aria-controls="menuPop"><svg viewBox="0 0 24 24">','<button class="icon-btn mobile-menu" id="menu" aria-label="Открыть меню" aria-expanded="false" aria-controls="menuPop"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">'),('<button class="icon-btn modal-close" type="button" id="closeDialog" aria-label="Закрыть"><svg viewBox="0 0 24 24">','<button class="icon-btn modal-close" type="button" id="closeDialog" aria-label="Закрыть"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">')]
for a,b in pairs:
 assert s.count(a)==1,a
 s=s.replace(a,b)
p.write_text(s)
p=Path('styles/main.css');s=p.read_text()
s+='''
/* OI functional line family: keep the separate solid 36-unit service glyphs. */
@media screen{
 :is(.icon-btn,.share-service,.work-guide-link,.header-contact,.btn,.contact-channel,.modal-channel,.footer-max,.related-overview) svg:not(.oi-micro),.chapter-arrow,.result-arrow{
  stroke-linecap:round;stroke-linejoin:round;
 }
 .home-page .clarity-options button{min-height:44px}
}
@media screen and (prefers-reduced-motion:no-preference){
 :root:not(.economy) .home-page .clarity-options button:active:not(:disabled){scale:.985;transition:scale var(--living-press) var(--motion-ease)}
}
@media screen and (prefers-reduced-motion:reduce){
 .home-page .clarity-options button:active{scale:none!important}
}
.economy .home-page .clarity-options button:active{scale:none!important}
'''
p.write_text(s)
