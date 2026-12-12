'use strict';
(() => {
const root = document.documentElement;
const $ = id => document.getElementById(id);
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const desktop = matchMedia('(min-width: 801px)');
const fine = matchMedia('(pointer: fine) and (hover: hover)');
const reduceEffects = () => reduced.matches || root.classList.contains('economy');
const guide = $('workGuide');
const controls = $('workflowControl');
const tabs = Array.from(document.querySelectorAll('[data-pick-workflow]'));
const panels = new Map(Array.from(document.querySelectorAll('[data-workflow]'), el => [el.dataset.workflow, el]));
let active = 'reg';
function alignLens() {
  const tab = tabs.find(button => button.dataset.pickWorkflow === active);
  if (!tab || !desktop.matches) return;
  controls.style.setProperty('--tab-y', `${tab.offsetTop}px`);
  controls.style.setProperty('--tab-height', `${tab.offsetHeight}px`);
}
function pick(key, announce = false) {
  const panel = panels.get(key);
  if (!panel) return;
  active = key;
  for (const [service, detail] of panels) {
    detail.open = service === key;
    detail.classList.toggle('workflow-switching', service === key && announce && !reduceEffects());
  }
  for (const button of tabs) button.setAttribute('aria-pressed', String(button.dataset.pickWorkflow === key));
  alignLens();
  if (announce) $('workflowStatus').textContent = panel.querySelector('h3').textContent;
}
function syncService() {
  const id = location.hash.slice(1);
  const anchoredPanel = $(id)?.closest('[data-workflow]');
  const key = id === 'buhgalterskoe-obsluzhivanie' ? 'acc' : anchoredPanel?.dataset.workflow;
  if (!key) return;
  pick(key);
  if (desktop.matches) requestAnimationFrame(() => guide.scrollIntoView({ block: 'start' }));
  else requestAnimationFrame(() => panels.get(key).scrollIntoView({ block: 'start' }));
}
for (const tab of tabs) tab.addEventListener('click', () => {
  const key = tab.dataset.pickWorkflow;
  if (document.startViewTransition && !reduceEffects()) document.startViewTransition(() => pick(key, true));
  else pick(key, true);
});
for (const [key, detail] of panels) detail.addEventListener('toggle', () => {
  if (detail.open && !desktop.matches && key !== active) pick(key, true);
});
guide.classList.add('workflow-enhanced');
controls.hidden = false;
pick(active);
window.addEventListener('hashchange', syncService);
desktop.addEventListener('change', () => pick(active));
if ('ResizeObserver' in window) new ResizeObserver(alignLens).observe(controls);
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
  document.body.classList.toggle('menu-open', open);
  $('top').inert = open;
  $('requisites').inert = open;
  if (open) menuPop.querySelector('a')?.focus();
  menu.setAttribute('aria-expanded', String(open));
  menu.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
}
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
const marker = document.createElement('span');
marker.className = 'header-sentinel';
marker.setAttribute('aria-hidden', 'true');
const top = $('top');
const header = document.querySelector('.header-wrap');
top.prepend(marker);
if ('IntersectionObserver' in window) {
  new IntersectionObserver(([entry]) => header.classList.toggle('scrolled', !entry.isIntersecting), { rootMargin: '-95px 0px 0px' }).observe(marker);
  const nav = Array.from(document.querySelectorAll('.nav a[href^="#"]'));
  const setCurrent = id => nav.forEach(link => {
    if (link.hash === '#' + id) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  });
  const sections = new IntersectionObserver(entries => {
    for (const entry of entries) if (entry.isIntersecting) setCurrent(entry.target === marker ? 'top' : entry.target.id);
  }, { rootMargin: '-25% 0px -53% 0px' });
  for (const link of nav) {
    const target = link.hash === '#top' ? marker : $(link.hash.slice(1));
    if (target) sections.observe(target);
  }
  marker.id = 'topSentinel';
  setCurrent('top');
  const contact = new IntersectionObserver(entries => {
    for (const entry of entries) document.body.classList.toggle(entry.target.id === 'max' ? 'near-contact' : 'near-hero', entry.isIntersecting);
  });
  contact.observe($('max'));
  contact.observe(document.querySelector('.hero-copy'));
  document.body.classList.add('contact-observed');
}
const scene = $('scene');
const lens = scene.querySelector('.lg-lens');
const map = $('lensMap');
const transparency = matchMedia('(prefers-reduced-transparency: reduce)');
function supportsRefraction() {
  const brands = navigator.userAgentData?.brands;
  return (brands?.some(entry => entry.brand === 'Chromium') ?? /\bChrome\//.test(navigator.userAgent)) &&
    desktop.matches && fine.matches && CSS.supports('backdrop-filter', 'url(#lg-lens)') && !transparency.matches && !root.classList.contains('economy');
}
let lastSize = 0;
function makeMap() {
  if (!supportsRefraction()) {
    root.removeAttribute('data-refract');
    return;
  }
  const size = Math.round(lens.offsetWidth);
  if (size < 2) return;
  if (size !== lastSize) {
    lastSize = size;
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = size;
    const context = canvas.getContext('2d');
    if (!context) return;
    const pixels = context.createImageData(size, size);
    for (let y = 0; y < size; y++) {
      for (let x = 0; x < size; x++) {
        const horizontal = 2 * x / (size - 1) - 1;
        const vertical = 2 * y / (size - 1) - 1;
        const distance = Math.hypot(horizontal, vertical);
        const progress = Math.max(0, Math.min(1, (distance - .55) / .45));
        const displacement = 90 * progress * progress * (3 - 2 * progress);
        const index = (y * size + x) * 4;
        pixels.data[index] = 128 + horizontal * displacement;
        pixels.data[index + 1] = 128 + vertical * displacement;
        pixels.data[index + 2] = 128;
        pixels.data[index + 3] = 255;
      }
    }
    context.putImageData(pixels, 0, 0);
    map.setAttribute('href', canvas.toDataURL());
  }
  root.setAttribute('data-refract', '');
}
const replay = scene.querySelector('.replay');
const art = scene.querySelector('.scene-art');
let frame = 0;
function resetView() {
  cancelAnimationFrame(frame);
  frame = 0;
  for (const name of ['--mx', '--my', '--pitch', '--yaw']) art.style.removeProperty(name);
}
function startScene() {
  if (reduceEffects() || document.hidden) return;
  resetView();
  scene.classList.add('scene-playing');
  replay.setAttribute('aria-disabled', 'true');
}
function finishScene() {
  scene.classList.remove('scene-playing');
  replay.removeAttribute('aria-disabled');
  replay.hidden = reduceEffects();
  makeMap();
}
function syncMotion() {
  if (document.hidden || reduceEffects()) {
    resetView();
    finishScene();
  } else replay.hidden = false;
}
replay.addEventListener('click', () => {
  if (!scene.classList.contains('scene-playing')) startScene();
});
scene.addEventListener('animationend', event => {
  if (event.animationName === 'glide-lens') finishScene();
});
if ('IntersectionObserver' in window) {
  let first = true;
  const observer = new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting) {
      resetView();
      if (scene.classList.contains('scene-playing')) finishScene();
    } else if (first) {
      first = false;
      if (reduceEffects() || document.hidden) finishScene();
      else startScene();
      if ('ResizeObserver' in window) new ResizeObserver(() => {
        if (!scene.classList.contains('scene-playing')) makeMap();
      }).observe(lens);
    }
  });
  observer.observe(scene);
} else finishScene();
document.addEventListener('visibilitychange', syncMotion);
reduced.addEventListener('change', syncMotion);
transparency.addEventListener('change', makeMap);
navigator.connection?.addEventListener?.('change', syncMotion);
scene.addEventListener('pointermove', ({ clientX, clientY, pointerType }) => {
  if (frame || reduceEffects() || scene.classList.contains('scene-playing')) return;
  if (pointerType === 'mouse' && !fine.matches) return;
  frame = requestAnimationFrame(() => {
    frame = 0;
    const rect = scene.getBoundingClientRect();
    const x = Math.min(1, Math.max(0, (clientX - rect.left) / rect.width));
    const y = Math.min(1, Math.max(0, (clientY - rect.top) / rect.height));
    art.style.setProperty('--yaw', (x - .5) * 9 + 'deg');
    art.style.setProperty('--pitch', (.5 - y) * 8 + 'deg');
    art.style.setProperty('--mx', x * 100 + '%');
    art.style.setProperty('--my', y * 100 + '%');
  });
}, { passive: true });
scene.addEventListener('pointerleave', resetView);
scene.addEventListener('pointercancel', resetView);
})();
