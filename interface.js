'use strict';
(()=>{const root=document.documentElement,$=id=>document.getElementById(id),reduced=matchMedia('(prefers-reduced-motion: reduce)'),fine=matchMedia('(hover: hover) and (pointer: fine)');const reduceEffects=()=>reduced.matches||root.classList.contains('economy');
const workflowSelect = $('workflowSelect');
const workflowPanels = new Map([...document.querySelectorAll('[data-workflow]')].map(panel => [panel.dataset.workflow, panel]));
let active = 'reg';
function selectWorkflow(key) {
  const panel = workflowPanels.get(key);
  if (!panel) return;
  active = key;
  workflowSelect.value = key;
  for (const [service, article] of workflowPanels) article.hidden = service !== key;
  const title = panel.querySelector('h3').textContent;
  const url = panel.querySelector('.work-guide-link').getAttribute('href');
  $('detailTitle').textContent = title;
  $('detailDesc').textContent = panel.dataset.description;
  $('detailList').replaceChildren(...Array.from(panel.querySelectorAll('ol strong'), item => {
    const entry = document.createElement('li');
    entry.textContent = item.textContent;
    return entry;
  }));
  $('servicePageLink').href = url;
  $('detailShare').dataset.copyService = url;
  $('detailShare').setAttribute('aria-label', `Скопировать ссылку на услугу «${title}»`);
}
function syncService() {
  const match = [...workflowPanels].find(([, panel]) => '#' + panel.dataset.anchor === location.hash);
  if (match) selectWorkflow(match[0]);
}
workflowSelect.addEventListener('change', () => {
  selectWorkflow(workflowSelect.value);
  $('workflowStatus').textContent = `Показан порядок работ: ${workflowSelect.selectedOptions[0].textContent}`;
});
$('workflowControl').hidden = false;
window.addEventListener('hashchange', syncService);
syncService();
const dialog=$('consultDialog'),close=$('closeDialog'),leadForm=$('leadForm');
const canSendLead=!leadForm.hidden;
let previousFocus=null;document.querySelectorAll('[data-consult]').forEach(b=>b.addEventListener('click',()=>{if(!dialog.open){
  previousFocus=b;
  $('consultCopyStatus').textContent='';
  const feedback=b.hasAttribute('data-feedback');
  const requestedService=b.dataset.service||(b.hasAttribute('data-service-cta')?active:'');
  if(requestedService)leadForm.elements.service.value=requestedService;
  const value=requestedService||(canSendLead?leadForm.elements.service.value:'other');
  const label=leadForm.elements.service.selectedOptions[0]?.textContent;
  $('modalTitle').textContent=feedback?'Поделиться отзывом':'Обсудим ваш бизнес';
  $('modalContext').textContent=feedback?'Расскажите, с какой задачей обращались и что запомнилось в работе.':
    value!=='other'?label:'Расскажите, какая бухгалтерская задача стоит перед вами.';
  leadForm.hidden=!canSendLead||feedback;
  dialog.dispatchEvent(new CustomEvent('consultation:open',{detail:{service:feedback?'feedback':value}}));
  dialog.showModal();
  document.body.style.overflow='hidden';
}}));close.addEventListener('click',()=>dialog.close());dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});dialog.addEventListener('close',()=>{document.body.style.overflow='';previousFocus?.focus()});
document.addEventListener('DOMContentLoaded', () => {
  const request = new URL(location.href);
  const service = request.searchParams.get('consult');
  const contactButton = document.querySelector('#max [data-consult]');
  if (request.hash !== '#max' || !service || !contactButton || dialog.open
    || ![...leadForm.elements.service.options].some(option => option.value === service)) return;
  contactButton.dataset.service = service;
  contactButton.click();
  delete contactButton.dataset.service;
  request.searchParams.delete('consult');
  history.replaceState(null, '', request);
}, {once:true});
const menu = $('menu');
const menuPop = $('menuPop');
function toggleMenu(open) {
  menuPop.hidden = !open;
  menu.setAttribute('aria-expanded', String(open));
  menu.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
}
menu.addEventListener('click', () => toggleMenu(menuPop.hidden));
menuPop.addEventListener('click', event => {
  const link = event.target.closest('a');
  if (!link) return;
  toggleMenu(false);
  const target = link.hash && link.origin === location.origin && link.pathname === location.pathname
    ? document.getElementById(link.hash.slice(1)) : null;
  if (target) {
    if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
    target.focus({preventScroll: true});
  }
});
document.addEventListener('click', event => {
  if (!menuPop.hidden && !event.target.closest('.header-wrap')) toggleMenu(false);
});
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape' || menuPop.hidden) return;
  const restoreFocus = menuPop.contains(document.activeElement);
  toggleMenu(false);
  if (restoreFocus) menu.focus();
});

const toastTimers = new Map();
function toast(message) {
  const status = dialog.open ? $('consultCopyStatus') : $('toast');
  status.textContent = message;
  status.classList.add('visible');
  clearTimeout(toastTimers.get(status));
  toastTimers.set(status, setTimeout(() => {
    status.classList.remove('visible');
    if (status.id === 'consultCopyStatus') status.textContent = '';
    toastTimers.delete(status);
  }, 2700));
}
async function copyText(value) {
  if (navigator.clipboard && window.isSecureContext) {
    try {
      await navigator.clipboard.writeText(value);
      return;
    } catch {}
  }
  const input = document.createElement('textarea');
  input.value = value;
  input.readOnly = true;
  input.className = 'sr-only';
  const focused = document.activeElement;
  const host = document.querySelector('dialog[open]') ?? document.body;
  host.append(input);
  try {
    input.select();
    if (!document.execCommand('copy')) throw new Error('Copy unavailable');
  } finally {
    input.remove();
    focused?.focus({preventScroll: true});
  }
}
document.querySelectorAll('[data-copy]').forEach(button => button.addEventListener('click', async () => {
  const value = button.dataset.copy;
  try {
    await copyText(value);
    toast('Скопировано: ' + value);
  } catch {
    toast('Не удалось скопировать: ' + value);
  }
}));
document.querySelectorAll('[data-copy-service]').forEach(button => button.addEventListener('click', async () => {
  try {
    const url = new URL(button.dataset.copyService, location.href);
    url.search = '';
    await copyText(url.href);
    toast('Ссылка на услугу скопирована');
  } catch {
    toast('Не удалось скопировать ссылку');
  }
}));
let pointerFrame = 0;
let hoverGlass = null;
let pointerX = 0;
let pointerY = 0;
function resetShine() {
  if (!hoverGlass) return;
  hoverGlass.classList.remove('shine-live');
  hoverGlass.style.removeProperty('--shine-x');
  hoverGlass.style.removeProperty('--shine-y');
  hoverGlass = null;
}
window.addEventListener('pointermove', event => {
  if (!fine.matches || reduceEffects()) return;
  const next = event.target instanceof Element ? event.target.closest('.glass,.btn') : null;
  if (next !== hoverGlass) {
    resetShine();
    hoverGlass = next;
    if (hoverGlass) hoverGlass.classList.add('shine-live');
  }
  pointerX = event.clientX;
  pointerY = event.clientY;
  if (!hoverGlass || pointerFrame) return;
  pointerFrame = requestAnimationFrame(() => {
    pointerFrame = 0;
    if (!hoverGlass) return;
    const rect = hoverGlass.getBoundingClientRect();
    hoverGlass.style.setProperty('--shine-x', `${Math.round((pointerX - rect.left - rect.width / 2) * .24)}px`);
    hoverGlass.style.setProperty('--shine-y', `${Math.round((pointerY - rect.top - rect.height / 2) * .24)}px`);
  });
}, { passive: true });
window.addEventListener('scroll', resetShine, { passive: true });
window.addEventListener('resize', resetShine, { passive: true });
window.addEventListener('pointerout', event => { if (!event.relatedTarget) resetShine(); });
if ('IntersectionObserver' in window) {
  new IntersectionObserver(([entry]) => {
    root.classList.toggle('hero-offscreen', !entry.isIntersecting);
  }, { rootMargin: '160px' }).observe($('workGuide'));
}
document.addEventListener('visibilitychange', () => {
  root.classList.toggle('page-hidden', document.hidden);
});
})();
(()=>{const reduced=matchMedia('(prefers-reduced-motion: reduce)'),fine=matchMedia('(hover: hover) and (pointer: fine)');const buttons=[...document.querySelectorAll('.btn-primary')];for(const b of buttons){let r=null,frame=0,x=0,y=0;b.addEventListener('pointerenter',()=>{if(fine.matches&&!reduced.matches&&!document.documentElement.classList.contains('economy'))r=b.getBoundingClientRect()});b.addEventListener('pointermove',e=>{if(!r||reduced.matches||!fine.matches||document.documentElement.classList.contains('economy'))return;x=e.clientX;y=e.clientY;if(!frame)frame=requestAnimationFrame(()=>{frame=0;if(!r)return;b.style.setProperty('--mag-x',((x-r.left-r.width/2)/r.width*4.5).toFixed(1)+'px');b.style.setProperty('--mag-y',((y-r.top-r.height/2)/r.height*3).toFixed(1)+'px')})},{passive:true});b.addEventListener('pointerleave',()=>{r=null;cancelAnimationFrame(frame);frame=0;b.style.setProperty('--mag-x','0px');b.style.setProperty('--mag-y','0px')})}})();
(() => {
const root = document.documentElement;
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const fine = matchMedia('(hover: hover) and (pointer: fine)');
const progress=document.querySelector('.scroll-progress i'),header=document.querySelector('.header-wrap'),nav=[...document.querySelectorAll('.nav a')];let pending=0,total=1,reqTop=0,svcTop=0,reviewTop=0,activeAnchor='',wasScrolled=null;function measureScroll(){total=Math.max(1,document.documentElement.scrollHeight-innerHeight);reqTop=document.getElementById('requisites').getBoundingClientRect().top+scrollY-innerHeight*.65;svcTop=document.getElementById('services').getBoundingClientRect().top+scrollY-innerHeight*.5;reviewTop=document.getElementById('reviews').getBoundingClientRect().top+scrollY-innerHeight*.5;queue()}function updateScroll(){pending=0;const top=window.scrollY;progress.style.transform=`scaleX(${Math.min(1,Math.max(0,top/total))})`;if(!reduced.matches&&fine.matches&&!root.classList.contains('economy'))document.querySelector('.ambient').style.setProperty('--scroll',Math.min(40,top*.06)+'px');const scrolled=top>22;if(wasScrolled!==scrolled){wasScrolled=scrolled;header.classList.toggle('scrolled',scrolled)}const a=top>=reqTop?'#requisites':top>=reviewTop?'#reviews':top>=svcTop?'#services':'#top';if(a!==activeAnchor){activeAnchor=a;nav.forEach(n=>{if(n.getAttribute('href')===a)n.setAttribute('aria-current','location');else n.removeAttribute('aria-current')})}}function queue(){if(!pending)pending=requestAnimationFrame(updateScroll)}window.addEventListener('scroll',queue,{passive:true});window.addEventListener('resize',measureScroll,{passive:true});if('ResizeObserver'in window)new ResizeObserver(measureScroll).observe(document.body);document.fonts?.ready.then(measureScroll);measureScroll();
const dialog=document.getElementById('consultDialog'),close=document.getElementById('closeDialog');let closing=false;function animatedClose(e){if(!dialog.open)return;if(e)e.preventDefault();if(closing)return;if(reduced.matches){dialog.close();return}closing=true;dialog.classList.add('closing');setTimeout(()=>{if(dialog.open)dialog.close();dialog.classList.remove('closing');closing=false},190)}close.addEventListener('click',e=>{e.stopImmediatePropagation();animatedClose(e)},{capture:true});dialog.addEventListener('cancel',animatedClose);dialog.addEventListener('click',e=>{if(e.target===dialog){e.stopImmediatePropagation();animatedClose(e)}},{capture:true});dialog.addEventListener('close',()=>{dialog.classList.remove('closing');closing=false});

})();
