'use strict';
(() => {
const root = document.documentElement;
const $ = id => document.getElementById(id);
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const desktop = matchMedia('(min-width: 901px)');
const reduceEffects = () => reduced.matches || root.classList.contains('economy') || navigator.connection?.saveData === true;
const guide = $('workGuide');
const controls = $('workflowControl');
const tabs = Array.from(document.querySelectorAll('[data-pick-workflow]'));
const panels = new Map(Array.from(document.querySelectorAll('[data-workflow]'), el => [el.dataset.workflow, el]));
let active,requested=null,requestTimer=0;
function clearRequested(){requested=null;clearTimeout(requestTimer)}
function selectService(key, announce = false) {
  if (!panels.has(key)) return;
  const changed = key !== active;
  active = key;
  if (changed) {
    for (const tab of tabs) {
      const match = tab.dataset.pickWorkflow === key;
      tab.setAttribute('aria-pressed', String(match));
      if (match && !desktop.matches) {
        const rail = tab.parentElement;
        const left=tab.offsetLeft-rail.scrollLeft;
        if(left<8||left+tab.offsetWidth>rail.clientWidth-8){
          // Passive scroll-spy updates must not start competing smooth scrolls.
          if(announce||!rail.contains(document.activeElement))rail.scrollTo({left:tab.offsetLeft-(rail.clientWidth-tab.offsetWidth)/2,behavior:announce&&!reduceEffects()?'smooth':'instant'});
        }
      }
    }
  }
  if (announce) {
    $('workflowStatus').textContent = panels.get(key).querySelector('h3').textContent;
    guide.dispatchEvent(new CustomEvent('workflowchange',{detail:{key,button:tabs.find(tab=>tab.dataset.pickWorkflow===key)}}));
  }
}
function goToService(key, focus=false) {
  const panel = panels.get(key);
  if (!panel) return;
  clearRequested();requested=key;requestTimer=setTimeout(()=>{clearRequested();scheduleIndex()},1500);
  selectService(key, true);
  if (focus) panel.focus({preventScroll:true});
  panel.scrollIntoView({block:'start',behavior:reduceEffects()?'instant':'smooth'});
}
function syncService(){
  const target=$(location.hash.slice(1));
  const key=target?.id==='buhgalterskoe-obsluzhivanie'?'acc':target?.closest('[data-workflow]')?.dataset.workflow;
  if (!key) return;
  const inner=target.closest('.work-contents');
  if (inner) inner.open=true;
  requestAnimationFrame(()=>goToService(key));
}
for (const tab of tabs) tab.addEventListener('click',e=>goToService(tab.dataset.pickWorkflow,e.detail===0));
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

guide.classList.add('workflow-enhanced');
controls.hidden=false;
let pending=false,guideVisible=true;
function updateIndex(){
  pending=false;
  if(!guideVisible)return;
  const line=Math.min(innerHeight*.44,desktop.matches?340:295);
  let current='acc';
  for(const [key,panel] of panels) {
    if(panel.getBoundingClientRect().top>line) break;
    current=key;
  }
  if(requested&&current!==requested)return;
  if(requested)clearRequested();
  selectService(current);
}
function scheduleIndex(){
  if(guideVisible&&!pending){ pending=true;requestAnimationFrame(updateIndex); }
}
// Do not measure five service panels on every scroll frame across the entire homepage.
if('IntersectionObserver' in window)new IntersectionObserver(([entry])=>{
  guideVisible=entry.isIntersecting;
  if(guideVisible)scheduleIndex();
},{rootMargin:'120px 0px'}).observe(guide);
window.addEventListener('scroll',scheduleIndex,{passive:true});
for(const type of ['wheel','touchstart'])window.addEventListener(type,()=>{if(requested){clearRequested();scheduleIndex()}},{passive:true});
window.addEventListener('keydown',event=>{if(requested&&['PageUp','PageDown','Home','End','ArrowUp','ArrowDown',' '].includes(event.key)){clearRequested();scheduleIndex()}});
window.addEventListener('resize',scheduleIndex);
window.addEventListener('hashchange',syncService);
if('ResizeObserver' in window)new ResizeObserver(scheduleIndex).observe(guide);
updateIndex();
syncService();
const dialog=$('consultDialog'),close=$('closeDialog'),leadForm=$('leadForm');
const canSendLead=!leadForm.hidden;
let previousFocus=null;document.querySelectorAll('[data-consult]').forEach(b=>b.addEventListener('click',event=>{
  if (typeof dialog.showModal !== 'function') return;
  if (b instanceof HTMLAnchorElement) event.preventDefault();
  if(!dialog.open){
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
  dialog.dispatchEvent(new CustomEvent('consultation:open',{detail:{service:feedback?'feedback':value,fromQuiz:b.id==='recommendationConsult'}}));
  dialog.showModal();
  document.body.style.overflow='hidden';
}}));close.addEventListener('click',()=>dialog.close());dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});dialog.addEventListener('close',()=>{document.body.style.overflow='';previousFocus?.focus()});
// Modal-only keyboard cycle: native dialog provides inert background; explicitly
// wrap at its visible endpoints so Tab cannot fall into browser chrome.
dialog.addEventListener('keydown',event=>{
  if(!dialog.open||event.key!=='Tab'||event.defaultPrevented)return;
  const targets=[...dialog.querySelectorAll('a[href],button,input,select,textarea,summary,[tabindex]')].filter(el=>{
    if(el.tabIndex<0||el.matches(':disabled')||el.closest('[hidden],[inert]')||!el.getClientRects().length||getComputedStyle(el).visibility!=='visible')return false;
    const collapsed=el.closest('details:not([open])');
    return !collapsed||collapsed.querySelector(':scope > summary')?.contains(el);
  });
  const first=targets[0],last=targets.at(-1),active=document.activeElement;
  if(!first)return;
  if(!targets.includes(active)||(event.shiftKey?active===first:active===last)){
    event.preventDefault();
    (event.shiftKey?last:first).focus();
  }
});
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
  document.body.classList.toggle('menu-open', open);
  $('top').inert = open;
  $('requisites').inert = open;
  if (open) menuPop.querySelector('a')?.focus();
  menu.setAttribute('aria-expanded', String(open));
  menu.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
}
document.querySelector('.brand').addEventListener('click', () => {
  if (!menuPop.hidden) toggleMenu(false);
});
menu.addEventListener('click', () => toggleMenu(menuPop.hidden));
desktop.addEventListener('change', () => { if (desktop.matches && !menuPop.hidden) toggleMenu(false); });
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
    button.dispatchEvent(new CustomEvent('copyconfirmed',{bubbles:true}));
    const label = button.querySelector('span');
    if (label && button.classList.contains('contact-phone')) {
      label.textContent = 'Скопировано';
      button.classList.add('copied');
      clearTimeout(toastTimers.get(button));
      toastTimers.set(button, setTimeout(() => {
        label.textContent = 'Скопировать';
        button.classList.remove('copied');
        toastTimers.delete(button);
      }, 2400));
    }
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
    button.dispatchEvent(new CustomEvent('copyconfirmed',{bubbles:true}));
  } catch {
    toast('Не удалось скопировать ссылку');
  }
}));
// Keep a narrow observation strip below the sticky header. A percentage rootMargin
// would be resolved against viewport width, putting the strip off screen on laptops.
if ('IntersectionObserver' in window) {
  const links = Array.from(document.querySelectorAll('.nav a[href^="#"]'));
  const sections = links.map(link => $(link.hash.slice(1))).filter(Boolean);
  let observer;
  function observeSections() {
    observer?.disconnect();
    const y = Math.min(174, Math.round(innerHeight * .3));
    observer = new IntersectionObserver(() => {
      const current = sections.find(section => {
        const rect = section.getBoundingClientRect();
        return rect.top <= y + 1 && rect.bottom >= y;
      });
      for (const link of links) {
        if (current && link.hash === '#' + current.id) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      }
    }, {rootMargin:'-' + y + 'px 0px -' + (innerHeight - y - 2) + 'px 0px'});
    sections.forEach(section => observer.observe(section));
  }
  function updateNavigation() {
    observer?.disconnect();
    if (desktop.matches) requestAnimationFrame(observeSections);
  }
  updateNavigation();
  window.addEventListener('resize', updateNavigation);
}
// The example works independently of the decorative scene and remains usable
// with motion disabled. The two sides share a grid cell so the button stays put.
const report = $('report');
const toggle = $('sortPapers');
toggle.hidden = false;
toggle.addEventListener('click', () => {
  const sorted = report.classList.toggle('sorted');
  report.querySelector('.papers').setAttribute('aria-hidden', String(sorted));
  report.querySelector('.summary-print').setAttribute('aria-hidden', String(!sorted));
  report.setAttribute('aria-labelledby', sorted ? 'summaryTitle' : 'reportTitle');
  toggle.querySelector('span').textContent = sorted ? 'К документам' : 'Собрать отчёт';
  $('sceneResult').textContent = sorted
    ? 'За 25 июня поступило 48 000 рублей, потрачено 12 500 рублей. Итого плюс 35 500 рублей. Поступление учтено один раз по выписке.'
    : 'Документы за 25 июня. Акт на 48 000 рублей, поступление по выписке 48 000 рублей и расход по чеку 12 500 рублей.';
  report.dispatchEvent(new Event('reportchange'));
});

// Inspect the evidence behind the illustrative report. The text remains
// readable without JavaScript; only the enhanced controls are hidden.
const anatomy=$('reportAnatomy');
if(anatomy){
  const buttons=[...anatomy.querySelectorAll('[data-report-pick]')];
  const notes=[...anatomy.querySelectorAll('[data-report-note]')];
  const status=$('reportAnatomyStatus');
  function selectEvidence(key,announce=false){
    if(!notes.some(note=>note.dataset.reportNote===key))return;
    for(const btn of buttons)btn.setAttribute('aria-pressed',String(btn.dataset.reportPick===key));
    for(const note of notes)note.hidden=note.dataset.reportNote!==key;
    if(announce){
      if(report.classList.contains('sorted'))toggle.click();
      report.dataset.evidence=key;
      status.textContent=notes.find(note=>note.dataset.reportNote===key).textContent.trim();
      report.dispatchEvent(new CustomEvent('reportinspect',{detail:{key}}));
    }
  }
  buttons.forEach(btn=>btn.addEventListener('click',()=>selectEvidence(btn.dataset.reportPick,true)));
  report.addEventListener('reportchange',()=>{delete report.dataset.evidence});
  if(buttons.length===3&&notes.length===3){
    selectEvidence('act');
    anatomy.querySelector('.anatomy-options').hidden=false;
    anatomy.dataset.enhanced='true';
  }
}

// Illustrative payment calendar. Static panels remain readable without JavaScript.
const clarityBoard=$('clarityBoard');
if(clarityBoard){
  const choices=[...clarityBoard.querySelectorAll('[data-clarity-pick]')];
  const scenarios=[...clarityBoard.querySelectorAll('[data-clarity-panel]')];
  const group=clarityBoard.querySelector('.clarity-options');
  const status=$('clarityStatus');
  let chosen=null;
  function showClarity(key,announce=false){
    if(!scenarios.some(panel=>panel.dataset.clarityPanel===key)||key===chosen)return;
    chosen=key;
    for(const choice of choices)choice.setAttribute('aria-pressed',String(choice.dataset.clarityPick===key));
    for(const panel of scenarios)panel.hidden=panel.dataset.clarityPanel!==key;
    if(announce){
      const current=scenarios.find(panel=>panel.dataset.clarityPanel===key);
      status.textContent=current.querySelector('.clarity-insight').textContent.trim();
      clarityBoard.dispatchEvent(new CustomEvent('claritychange',{detail:{key}}));
    }
  }
  for(const choice of choices)choice.addEventListener('click',()=>showClarity(choice.dataset.clarityPick,true));
  if(choices.length&&scenarios.length&&group){showClarity(choices[0].dataset.clarityPick);group.hidden=false;clarityBoard.dataset.enhanced='true'}
}

// Keep the list on this page. No files, storage or form submission.
for (const list of document.querySelectorAll('.checklists details')) {
  const items = [...list.querySelectorAll('input')];
  const count = document.createElement('span');
  count.className = 'list-count';
  count.setAttribute('role','status');
  list.querySelector('summary').append(count);
  function updateCount() {
    const done = items.filter(item => item.checked).length;
    count.textContent = done + '/' + items.length;
    count.setAttribute('aria-label', 'Готово ' + done + ' из ' + items.length);
    list.classList.toggle('complete', done === items.length);
  }
  updateCount();
  list.addEventListener('change', updateCount);
}

const scene = $('scene');
if (!scene || scene.classList.contains('interactive') || !scene.querySelector('video')) return;
const film = scene.querySelector('video');
const replay = $('replay');
const codecs = [
  ['mp4', 'video/mp4; codecs="avc1.64001f"'],
  ['webm', 'video/webm; codecs="vp9"'],
].filter(([, type]) => film.canPlayType(type));
let inView = false;
let userPaused = false;
let format = 0;
let theme;
let watchdog, attempt = 0;

// The same six seconds at 12 fps for browsers that disallow inline playback.
const canvas = document.createElement('canvas');
canvas.width = 336;
canvas.height = 288;
const ctx = canvas.getContext('2d');
const sheet = new Image();
let frame = 0, tick, failed = false;
function showControl(playing) {
  replay.hidden = reduceEffects() || failed;
  replay.classList.toggle('running', playing);
  replay.title = playing ? 'Приостановить анимацию' : 'Включить анимацию';
  replay.setAttribute('aria-label', replay.title);
}
function releaseFilm() {
  scene.classList.remove('has-frame');
  if (film.hasAttribute('src')) {
    film.removeAttribute('src');
    film.load();
  }
}
function drawFrames() {
  const url = film.getAttribute('data-' + theme + 'frames');
  if (sheet.getAttribute('src') !== url) {
    sheet.src = url;
    return;
  }
  if (!sheet.complete || !sheet.naturalWidth || !ctx) return;
  if (!canvas.isConnected) film.after(canvas);
  const start = performance.now() - frame * 1000 / 12;
  function paint() {
    frame = Math.floor((performance.now() - start) * 12 / 1000) % 72;
    const {width:w, height:h} = canvas;
    ctx.drawImage(sheet, frame%8*w, Math.floor(frame/8)*h, w,h, 0,0,w,h);
    tick = setTimeout(paint, 1000 / 12);
  }
  paint();
  showControl(true);
}
sheet.onload = () => updateMotion();
sheet.onerror = () => {
  failed = true;
  canvas.remove();
  showControl(false);
};
function fallback() {
  format = codecs.length;
  releaseFilm();
  updateMotion();
}
function updateMotion() {
  const id = ++attempt;
  clearTimeout(watchdog);
  clearTimeout(tick);
  const nextTheme = root.dataset.theme === 'dark' ? 'dark-' : '';
  if (theme !== nextTheme || reduceEffects()) {
    canvas.remove();
    releaseFilm();
    failed = false;
  }
  theme = nextTheme;
  if (reduceEffects() || failed || document.hidden || !inView || userPaused) {
    film.pause();
    showControl(false);
    return;
  }
  if (!codecs[format]) return drawFrames();
  film.muted = true;
  film.playsInline = true;
  if (!film.hasAttribute('src')) film.src = film.getAttribute('data-' + theme + codecs[format][0]);
  // Also catch a player which accepts play() but never advances.
  let last = film.currentTime;
  function checkProgress() {
    if (id !== attempt || document.hidden) return;
    if (film.currentTime === last) return fallback();
    last = film.currentTime;
    watchdog = setTimeout(checkProgress, 2800);
  }
  watchdog = setTimeout(checkProgress, 5000);
  film.play().catch(error => {
    if (id !== attempt) return;
    // Unsupported codecs should try the next source; autoplay denial uses the sprite.
    if(error.name==='NotSupportedError'){format++;releaseFilm();updateMotion()}
    else fallback();
  });
}
film.addEventListener('playing', () => {
  if (film.paused || reduceEffects() || !codecs[format]) return;
  scene.classList.add('has-frame');
  showControl(true);
});
film.addEventListener('pause', () => {
  if (codecs[format] && film.paused) showControl(false);
});
film.addEventListener('error', () => {
  if (!film.error || !film.hasAttribute('src')) return;
  format++;
  releaseFilm();
  updateMotion();
});
replay.addEventListener('click', () => {
  userPaused = replay.classList.contains('running');
  updateMotion();
});
window.addEventListener('pageshow', updateMotion);
new MutationObserver(updateMotion).observe(root, {attributes:true, attributeFilter:['data-theme','class']});
reduced.addEventListener('change',updateMotion);
navigator.connection?.addEventListener?.('change',updateMotion);
document.addEventListener('visibilitychange',updateMotion);
if ('IntersectionObserver' in window) {
  new IntersectionObserver(([entry]) => {
    inView = entry.isIntersecting && entry.intersectionRatio >= .12;
    updateMotion();
  },{threshold:.12}).observe(scene);
} else {
  inView = true;
  updateMotion();
}
})();
