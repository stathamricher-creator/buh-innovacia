'use strict';
(() => {
const root = document.documentElement;
const $ = id => document.getElementById(id);
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const desktop = matchMedia('(min-width: 901px)');
// Data saving limits transfers, not low-cost CSS effects. Respect the system
// motion preference unless a visitor explicitly enables motion on this page.
let motionOverride = false;
try { motionOverride = sessionStorage.getItem('buh-motion') === 'on'; } catch {}
const reduceEffects = () => reduced.matches && !motionOverride;
function syncMotionPreference() {
  root.dataset.motion = reduceEffects() ? 'off' : 'on';
}
syncMotionPreference();
const guide = $('workGuide');
const controls = $('workflowControl');
const tabs = Array.from(document.querySelectorAll('[data-pick-workflow]'));
const panels = new Map(Array.from(document.querySelectorAll('[data-workflow]'), el => [el.dataset.workflow, el]));
let active = 'acc';
function pick(key, announce = false) {
  const panel = panels.get(key);
  if (!panel) return;
  active = key;
  for (const [service, detail] of panels) {
    detail.open = service === key;
    detail.classList.toggle('workflow-switching', service === key && announce && !reduceEffects());
  }
  for (const button of tabs) button.setAttribute('aria-pressed', String(button.dataset.pickWorkflow === key));
  if (announce) $('workflowStatus').textContent = panel.querySelector('h3').textContent;
}
function syncService() {
  const id = location.hash.slice(1);
  const anchoredPanel = $(id)?.closest('[data-workflow]');
  const key = id === 'buhgalterskoe-obsluzhivanie' ? 'acc' : anchoredPanel?.dataset.workflow;
  if (!key) return;
  pick(key);
  const inner = $(id)?.closest('.work-contents');
  if (inner) inner.open = true;
  if (desktop.matches) requestAnimationFrame(() => guide.scrollIntoView({ block: 'start' }));
  else requestAnimationFrame(() => panels.get(key).scrollIntoView({ block: 'start' }));
}
for (const tab of tabs) tab.addEventListener('click', () => {
  const key = tab.dataset.pickWorkflow;
  pick(key, true);
});
for (const [key, detail] of panels) detail.addEventListener('toggle', () => {
  if (!detail.open || desktop.matches || key === active) return;
  pick(key, true);
  // Collapsing a previous service can move the newly opened heading above the viewport.
  requestAnimationFrame(() => {
    if (desktop.matches || !detail.open || key !== active) return;
    const rect = detail.getBoundingClientRect();
    if (rect.top < 78 || rect.top > innerHeight / 3) detail.scrollIntoView({block:'start'});
  });
});
guide.classList.add('workflow-enhanced');
controls.hidden = false;
if (desktop.matches) pick(active);
window.addEventListener('hashchange', syncService);
desktop.addEventListener('change', () => pick(active));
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
});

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
const film = scene.querySelector('video');
const replay = $('replay');
const codecs = [
  ['mp4', 'video/mp4; codecs="avc1.64001f"'],
  ['webm', 'video/webm; codecs="vp9"'],
].filter(([, type]) => film.canPlayType(type));
if (!codecs.length) codecs.push(['mp4', 'video/mp4'], ['webm', 'video/webm']);
let inView = false, userPaused = false, format = 0, theme;
let watchdog, attempt = 0, blocked = false, exhausted = false;
let scrollQueued = false;
const eligible = () => !reduceEffects() && !document.hidden && inView && !userPaused;
film.muted = film.defaultMuted = film.playsInline = true;
film.setAttribute('muted', '');
film.setAttribute('playsinline', '');
film.setAttribute('webkit-playsinline', '');
function showControl(playing) {
  replay.hidden = false;
  replay.classList.toggle('running', playing);
  replay.title = playing ? 'Приостановить анимацию'
    : reduceEffects() ? 'Включить анимации сайта'
    : blocked || exhausted ? 'Запустить видео высокого качества' : 'Включить анимацию';
  replay.setAttribute('aria-label', replay.title);
}
function showPoster(animate) {
  scene.classList.remove('has-frame');
  scene.classList.toggle('motion-poster', animate && eligible());
  showControl(false);
}
function releaseFilm() {
  scene.classList.remove('has-frame');
  film.autoplay = false;
  film.pause();
  if (film.hasAttribute('src')) {
    film.removeAttribute('src');
    film.load();
  }
}
function nextFormat(id) {
  if (id !== attempt) return;
  ++attempt;
  clearTimeout(watchdog);
  format++;
  releaseFilm();
  if (format >= codecs.length) exhausted = true;
  updateMotion();
}
function revealFilm() {
  if (!eligible() || film.paused || film.readyState < 2 || blocked || exhausted) return;
  scene.classList.remove('motion-poster');
  scene.classList.add('has-frame');
  showControl(true);
}
function updateMotion() {
  const id = ++attempt;
  clearTimeout(watchdog);
  const nextTheme = root.dataset.theme === 'dark' ? 'dark-' : '';
  if (theme !== nextTheme) {
    theme = nextTheme;
    format = 0;
    blocked = exhausted = false;
    releaseFilm();
  }
  if (!eligible()) {
    film.autoplay = false;
    film.pause();
    if (reduceEffects()) releaseFilm();
    scene.classList.remove('motion-poster');
    showControl(false);
    return;
  }
  if (blocked || exhausted) {
    showPoster(true);
    return;
  }
  // Start CSS motion immediately, including when native video is buffering.
  if (film.paused || film.readyState < 2) showPoster(true);
  else revealFilm();
  film.autoplay = true;
  film.muted = film.defaultMuted = true;
  if (!film.hasAttribute('src')) {
    film.src = film.getAttribute('data-' + theme + codecs[format][0]);
  }
  let last = film.currentTime;
  function checkProgress() {
    if (id !== attempt || !eligible()) return;
    if (Math.abs(film.currentTime - last) < .001) return nextFormat(id);
    last = film.currentTime;
    watchdog = setTimeout(checkProgress, 6500);
  }
  watchdog = setTimeout(checkProgress, 12000);
  const play = film.play();
  play?.then(() => { if (id === attempt) revealFilm(); }).catch(error => {
    if (id !== attempt || !eligible()) return;
    if (error.name === 'NotAllowedError') {
      blocked = true;
      clearTimeout(watchdog);
      film.autoplay = false;
      film.pause();
      showPoster(true);
    } else if (error.name !== 'AbortError') {
      nextFormat(id);
    }
  });
}
film.addEventListener('playing', revealFilm);
film.addEventListener('timeupdate', revealFilm);
film.addEventListener('pause', () => {
  if (film.paused && eligible()) showPoster(true);
});
film.addEventListener('error', () => {
  if (!film.error || !film.hasAttribute('src') || blocked || exhausted) return;
  nextFormat(attempt);
});
function readVisibility() {
  const rect = scene.getBoundingClientRect();
  const height = window.visualViewport?.height || innerHeight;
  const visible = rect.bottom > 0 && rect.top < height;
  if (inView !== visible) {
    inView = visible;
    updateMotion();
  }
}
function scheduleVisibility() {
  if (scrollQueued) return;
  scrollQueued = true;
  requestAnimationFrame(() => { scrollQueued = false; readVisibility(); });
}
replay.addEventListener('click', () => {
  if (reduceEffects()) {
    motionOverride = true;
    try { sessionStorage.setItem('buh-motion', 'on'); } catch {}
    syncMotionPreference();
  }
  if (replay.classList.contains('running')) {
    userPaused = true;
  } else {
    userPaused = false;
    if (blocked || exhausted) {
      blocked = exhausted = false;
      format = 0;
      releaseFilm();
    }
  }
  // Invoke play() directly within a genuine touch gesture.
  inView = true;
  updateMotion();
});
window.addEventListener('pageshow', () => { readVisibility(); updateMotion(); });
new MutationObserver(updateMotion).observe(root, {attributes:true, attributeFilter:['data-theme']});
const preferenceChanged = () => { syncMotionPreference(); updateMotion(); };
if (reduced.addEventListener) reduced.addEventListener('change', preferenceChanged);
else reduced.addListener?.(preferenceChanged);
document.addEventListener('visibilitychange',updateMotion);
if ('IntersectionObserver' in window) {
  new IntersectionObserver(scheduleVisibility,{threshold:[0,.12]}).observe(scene);
}
window.addEventListener('scroll', scheduleVisibility, {passive:true});
window.addEventListener('resize', scheduleVisibility, {passive:true});
window.visualViewport?.addEventListener('resize', scheduleVisibility, {passive:true});
readVisibility();
showControl(false);
// Touch-friendly entrance effects, independent of hover and of data saving.
// Never hide content before observation and preserve the reduced-motion option.
if ('IntersectionObserver' in window) {
  const entrances = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting || reduceEffects()) continue;
      entrances.unobserve(entry.target);
      entry.target.classList.add('mobile-arrival');
      setTimeout(() => entry.target.classList.remove('mobile-arrival'), 800);
    }
  }, {threshold:.08});
  document.querySelectorAll('.work-entries > details,.quick,.section-intro,.prop,.report,.process-steps,.checklists,.faq-card').forEach(el => entrances.observe(el));
}
})();
