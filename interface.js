'use strict';
(()=>{const root=document.documentElement,$=id=>document.getElementById(id),reduced=matchMedia('(prefers-reduced-motion: reduce)'),fine=matchMedia('(hover: hover) and (pointer: fine)');const theme=$('theme'),themeIcon=$('themeIcon');
const systemTheme=matchMedia('(prefers-color-scheme: dark)');
let explicitTheme=false;
try { explicitTheme=['light','dark'].includes(localStorage.getItem('buh-theme')); } catch {}
systemTheme.addEventListener?.('change', event => {
  if(explicitTheme)return;
  root.dataset.theme=event.matches?'dark':'light';
  syncTheme();
});
navigator.connection?.addEventListener?.('change', () => {
  root.classList.toggle('economy', navigator.connection.saveData === true);
});
const reduceEffects=()=>reduced.matches||root.classList.contains('economy');function dark(){return root.dataset.theme==='dark'}function syncTheme(){theme.setAttribute('aria-pressed',String(dark()));theme.title=dark()?'Включить светлую тему':'Включить тёмную тему';themeIcon.innerHTML=dark()?'<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M4.9 4.9l1.5 1.5m11.2 11.2 1.5 1.5m0-14.2-1.5 1.5M6.4 17.6l-1.5 1.5"/>':'<path d="M20.5 15.4A8.8 8.8 0 0 1 8.6 3.5a8.8 8.8 0 1 0 11.9 11.9Z"/>'}syncTheme();theme.addEventListener('click',()=>{explicitTheme=true;root.dataset.theme=dark()?'light':'dark';try{localStorage.setItem('buh-theme',root.dataset.theme)}catch(e){}syncTheme()});
const modes={reg:{title:'Запуск бизнеса',tag:'Этапы работы',top:'Документы и регистрация',bottom:'Понятный процесс',m1:'ООО / ИП',m1sub:'Выбор формата бизнеса',m2:'Документы',m2sub:'Подготовка к подаче',detail:'Регистрация ООО и ИП',desc:'Помогаем выбрать организационную форму, подготовить документы и организовать начало работы.',items:['Выбор ОКВЭД','Подбор системы налогообложения','Подготовка регистрационных документов'],points:[111,111,84,83,82,59,60,62,36,26,20,18,14]},acc:{title:'Ведение бухучёта',tag:'Рабочий процесс',top:'Учёт и отчётность',bottom:'Контроль сроков',m1:'Учёт',m1sub:'Документы и операции',m2:'Отчётность',m2sub:'Подготовка и сдача',detail:'Ведение бухгалтерского учёта',desc:'Организуем регулярное ведение учёта, обработку первичных документов и подготовку отчётности.',items:['Первичные документы и банковские операции','Расчёт зарплаты и налогов','Подготовка бухгалтерской и налоговой отчётности'],points:[105,106,65,72,80,40,52,48,29,39,32,12,17]},restore:{title:'Восстановление учёта',tag:'Сверка данных',top:'Анализ и восстановление',bottom:'Порядок в документах',m1:'Анализ',m1sub:'Выявление расхождений',m2:'Сверка',m2sub:'Исправление данных',detail:'Восстановление учёта',desc:'Анализируем состояние учёта за прошлые периоды, выявляем пробелы и помогаем привести документы в порядок.',items:['Проверка бухгалтерской базы','Восстановление недостающих данных','Сверка расчётов и исправление ошибок'],points:[118,116,112,102,92,76,71,55,43,32,23,19,12]}};
let active='reg',curr=modes.reg.points.slice(),morph=0;function path(p){return`M5 ${p[0]}C39 ${p[1]} 51 ${p[2]} 89 ${p[3]}C123 ${p[4]} 151 ${p[5]} 183 ${p[6]}C229 ${p[7]} 248 ${p[8]} 280 ${p[9]}C300 ${p[10]} 311 ${p[11]} 325 ${p[12]}`}function setPath(p){const d=path(p.map(v=>Math.round(v*10)/10));$('chartLine').setAttribute('d',d);$('chartArea').setAttribute('d',d+'L325 127H5Z');$('chartDot').setAttribute('cy',p[12]);$('chartHalo').setAttribute('cy',p[12])}function animatePath(target){cancelAnimationFrame(morph);if(reduceEffects()){curr=target.slice();setPath(curr);return}const start=curr.slice(),t0=performance.now();function run(t){const a=Math.min(1,(t-t0)/640),e=1-Math.pow(1-a,4);curr=start.map((x,i)=>x+(target[i]-x)*e);setPath(curr);if(a<1)morph=requestAnimationFrame(run)}morph=requestAnimationFrame(run)}const serviceBtns=[...document.querySelectorAll('[data-mode]')];function setMode(key){if(!modes[key]||active===key)return;active=key;const m=modes[key];serviceBtns.forEach(b=>{const sel=b.dataset.mode===key;b.classList.toggle('active',sel);b.setAttribute('aria-pressed',String(sel))});const map={dashTitle:'title',dashTag:'tag',floatTop:'top',floatBottom:'bottom',m1:'m1',m1sub:'m1sub',m2:'m2',m2sub:'m2sub',detailTitle:'detail',detailDesc:'desc'};for(const [id,k] of Object.entries(map))$(id).textContent=m[k];$('detailList').replaceChildren(...m.items.map(item=>{const li=document.createElement('li');li.textContent=item;return li}));const panel=$('detailPanel');panel.getAnimations?.().forEach(a=>a.cancel());if(!reduceEffects()&&panel.animate)panel.animate([{opacity:.65,transform:'translateY(4px)'},{opacity:1,transform:'none'}],{duration:280,easing:'cubic-bezier(.2,.8,.2,1)'});animatePath(m.points);
const share = $('detailShare');
share.dataset.copyService = serviceAnchors[key];
share.setAttribute('aria-label', `Скопировать ссылку на услугу «${m.detail}»`);
const illustration = $('visual');
illustration.dataset.service = key;
illustration.dispatchEvent(new Event('servicechange'));
}const serviceAnchors={reg:'registration',acc:'accounting',restore:'restoration'};
const syncService=()=>{
  const key=Object.keys(serviceAnchors).find(k=>'#'+serviceAnchors[k]===location.hash);
  if(key)setMode(key);
};
serviceBtns.forEach(b=>b.addEventListener('click',()=>{
  setMode(b.dataset.mode);
  const hash='#'+serviceAnchors[b.dataset.mode];
  if(location.hash!==hash)history.pushState(null,'',hash);
}));
window.addEventListener('hashchange',syncService);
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
  const url = new URL(location.href);
  url.search = '';
  url.hash = button.dataset.copyService;
  try {
    await copyText(url.href);
    toast('Ссылка на услугу скопирована');
  } catch {
    toast('Не удалось скопировать ссылку');
  }
}));
let x=0,y=0,pointerFrame=0,hoverGlass=null,hoverRect=null,visualRect=null,insideVisual=false;const visual=$('visual');function resetVisual(){insideVisual=false;visualRect=null;for(const [k,v] of [['--rx','0deg'],['--ry','0deg'],['--px','0px'],['--py','0px']])visual.style.setProperty(k,v)}function pointerTick(){pointerFrame=0;if(reduceEffects()||!fine.matches)return;if(insideVisual&&visualRect){const r=visualRect,nx=Math.max(-1,Math.min(1,(x-r.left-r.width/2)/(r.width/2))),ny=Math.max(-1,Math.min(1,(y-r.top-r.height/2)/(r.height/2)));visual.style.setProperty('--rx',(-ny*2.7).toFixed(2)+'deg');visual.style.setProperty('--ry',(nx*3.3).toFixed(2)+'deg');visual.style.setProperty('--px',(nx*5).toFixed(1)+'px');visual.style.setProperty('--py',(ny*4).toFixed(1)+'px')}if(hoverGlass&&hoverRect){const r=hoverRect;hoverGlass.style.setProperty('--shine-x',Math.round((x-r.left-r.width*.5)*.24)+'px');hoverGlass.style.setProperty('--shine-y',Math.round((y-r.top-r.height*.5)*.24)+'px')}}visual.addEventListener('pointerenter',()=>{if(fine.matches&&!reduceEffects()){insideVisual=true;visualRect=visual.getBoundingClientRect()}});visual.addEventListener('pointerleave',resetVisual);window.addEventListener('pointermove',e=>{if(!fine.matches||reduceEffects())return;x=e.clientX;y=e.clientY;const next=e.target instanceof Element?e.target.closest('.glass,.btn'):null;if(next!==hoverGlass){if(hoverGlass){hoverGlass.classList.remove('shine-live');hoverGlass.style.setProperty('--shine-x','0px');hoverGlass.style.setProperty('--shine-y','0px')}hoverGlass=next;hoverRect=next?next.getBoundingClientRect():null;if(next)next.classList.add('shine-live')}if((insideVisual||hoverGlass)&&!pointerFrame)pointerFrame=requestAnimationFrame(pointerTick)},{passive:true});window.addEventListener('scroll',()=>{if(insideVisual)resetVisual();hoverGlass?.classList.remove('shine-live');hoverGlass=null;hoverRect=null},{passive:true});window.addEventListener('resize',()=>{resetVisual();hoverGlass?.classList.remove('shine-live');hoverGlass=null;hoverRect=null},{passive:true});
if ('IntersectionObserver' in window) {
  new IntersectionObserver(([entry]) => {
    visual.classList.toggle('scene-offscreen', !entry.isIntersecting);
    root.classList.toggle('hero-offscreen', !entry.isIntersecting);
  }, { rootMargin: '160px' }).observe(visual);
}
document.addEventListener('visibilitychange', () => {
  root.classList.toggle('page-hidden', document.hidden);
});
})();
(()=>{const reduced=matchMedia('(prefers-reduced-motion: reduce)'),fine=matchMedia('(hover: hover) and (pointer: fine)');const buttons=[...document.querySelectorAll('.btn-primary')];for(const b of buttons){let r=null,frame=0,x=0,y=0;b.addEventListener('pointerenter',()=>{if(fine.matches&&!reduced.matches&&!document.documentElement.classList.contains('economy'))r=b.getBoundingClientRect()});b.addEventListener('pointermove',e=>{if(!r||reduced.matches||!fine.matches||document.documentElement.classList.contains('economy'))return;x=e.clientX;y=e.clientY;if(!frame)frame=requestAnimationFrame(()=>{frame=0;if(!r)return;b.style.setProperty('--mag-x',((x-r.left-r.width/2)/r.width*4.5).toFixed(1)+'px');b.style.setProperty('--mag-y',((y-r.top-r.height/2)/r.height*3).toFixed(1)+'px')})},{passive:true});b.addEventListener('pointerleave',()=>{r=null;cancelAnimationFrame(frame);frame=0;b.style.setProperty('--mag-x','0px');b.style.setProperty('--mag-y','0px')})}const choices=[...document.querySelectorAll('.service[data-mode]')];let t;choices.forEach((b,i)=>{b.addEventListener('click',()=>{if(reduced.matches)return;document.querySelectorAll('.dashboard .dash-head,.dashboard .dash-bottom').forEach(p=>{p.getAnimations?.().forEach(a=>a.cancel());p.animate?.([{opacity:.55,transform:'translateY(3px)'},{opacity:1,transform:'none'}],{duration:300,easing:'cubic-bezier(.2,.8,.2,1)'})})});b.addEventListener('keydown',e=>{let j;if(e.key==='ArrowRight'||e.key==='ArrowDown')j=(i+1)%choices.length;else if(e.key==='ArrowLeft'||e.key==='ArrowUp')j=(i-1+choices.length)%choices.length;else if(e.key==='Home')j=0;else if(e.key==='End')j=choices.length-1;else return;e.preventDefault();choices[j].focus();choices[j].click()})});})();
(()=>{'use strict';const root=document.documentElement,reduced=matchMedia('(prefers-reduced-motion: reduce)'),fine=matchMedia('(hover: hover) and (pointer: fine)'),line=document.getElementById('chartLine'),marker=document.getElementById('stepMarker'),steps=[...document.querySelectorAll('.chart-step')],guide=document.getElementById('stepGuide'),point=document.getElementById('stepPoint'),halo=document.getElementById('stepHalo');let selected=2,shown=2;
function positionMarker(i){if(!line||!marker)return;try{const length=line.getTotalLength(),p=line.getPointAtLength(length*[.12,.52,.9][i]);guide.setAttribute('x1',p.x);guide.setAttribute('x2',p.x);for(const node of [point,halo]){node.setAttribute('cx',p.x);node.setAttribute('cy',p.y)}marker.setAttribute('visibility','visible')}catch(e){marker.setAttribute('visibility','hidden')}}
const illustration = document.getElementById('visual');
const stages = {
  reg: [
    ['Подготовка', 'Форма бизнеса', 'Выбор ИП или ООО', 'Налоги', 'Подбор режима'],
    ['Оформление', 'ОКВЭД', 'Виды деятельности', 'Пакет документов', 'Подготовка к подаче'],
    ['Готовность', 'ООО / ИП', 'Выбор формата бизнеса', 'Документы', 'Подготовка к подаче'],
  ],
  acc: [
    ['Первичка', 'Документы', 'Первичные операции', 'Банк', 'Выписки и платежи'],
    ['Расчёты', 'Зарплата', 'Начисления и выплаты', 'Налоги', 'Расчёт обязательств'],
    ['Отчёты', 'Учёт', 'Документы и операции', 'Отчётность', 'Подготовка и сдача'],
  ],
  restore: [
    ['Проверка', 'Периоды', 'Оценка состояния учёта', 'Документы', 'Поиск недостающего'],
    ['Сверка', 'Расчёты', 'Поиск расхождений', 'Проверка', 'Сопоставление данных'],
    ['Исправление', 'Анализ', 'Выявление расхождений', 'Сверка', 'Исправление данных'],
  ],
};
function stageSet() {
  return stages[illustration.dataset.service] ?? stages.reg;
}
function updateMetrics(i) {
  const [, first, firstDetail, second, secondDetail] = stageSet()[i];
  const values = {m1:first, m1sub:firstDetail, m2:second, m2sub:secondDetail};
  for (const [id,value] of Object.entries(values)) document.getElementById(id).textContent = value;
}
function selectStep(i) {
  selected = i;
  shown = i;
  steps.forEach((button,j) => button.setAttribute('aria-pressed', String(j === i)));
  positionMarker(i);
  updateMetrics(i);
}
function updateStages() {
  const choices = stageSet();
  steps.forEach((button,i) => { button.textContent = choices[i][0]; });
  selectStep(selected);
}
illustration.addEventListener('servicechange', updateStages);
updateStages();
steps.forEach((b,i)=>{b.addEventListener('click',()=>selectStep(i));b.addEventListener('pointerenter',()=>{if(fine.matches){shown=i;positionMarker(i)}});b.addEventListener('pointerleave',()=>{shown=selected;positionMarker(selected)});b.addEventListener('focus',()=>{shown=i;positionMarker(i)});b.addEventListener('blur',()=>{shown=selected;positionMarker(selected)});b.addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;e.preventDefault();const n=e.key==='Home'?0:e.key==='End'?2:(i+(e.key==='ArrowRight'?1:2))%3;steps[n].focus();selectStep(n)})});
let markerFrame=0,markerTime=0;new MutationObserver(()=>{if(marker.getAttribute('visibility')!=='visible'||markerFrame)return;markerFrame=requestAnimationFrame(t=>{markerFrame=0;if(t-markerTime>=28){markerTime=t;positionMarker(shown)}else{markerFrame=requestAnimationFrame(()=>{markerFrame=0;markerTime=performance.now();positionMarker(shown)})}})}).observe(line,{attributes:true,attributeFilter:['d']});
const progress=document.querySelector('.scroll-progress i'),header=document.querySelector('.header-wrap'),nav=[...document.querySelectorAll('.nav a')];let pending=0,total=1,reqTop=0,svcTop=0,reviewTop=0,activeAnchor='',wasScrolled=null;function measureScroll(){total=Math.max(1,document.documentElement.scrollHeight-innerHeight);reqTop=document.getElementById('requisites').getBoundingClientRect().top+scrollY-innerHeight*.65;svcTop=document.getElementById('services').getBoundingClientRect().top+scrollY-innerHeight*.5;reviewTop=document.getElementById('reviews').getBoundingClientRect().top+scrollY-innerHeight*.5;queue()}function updateScroll(){pending=0;const top=window.scrollY;progress.style.transform=`scaleX(${Math.min(1,Math.max(0,top/total))})`;if(!reduced.matches&&fine.matches&&!root.classList.contains('economy'))document.querySelector('.ambient').style.setProperty('--scroll',Math.min(40,top*.06)+'px');const scrolled=top>22;if(wasScrolled!==scrolled){wasScrolled=scrolled;header.classList.toggle('scrolled',scrolled)}const a=top>=reqTop?'#requisites':top>=reviewTop?'#reviews':top>=svcTop?'#services':'#top';if(a!==activeAnchor){activeAnchor=a;nav.forEach(n=>{if(n.getAttribute('href')===a)n.setAttribute('aria-current','location');else n.removeAttribute('aria-current')})}}function queue(){if(!pending)pending=requestAnimationFrame(updateScroll)}window.addEventListener('scroll',queue,{passive:true});window.addEventListener('resize',measureScroll,{passive:true});if('ResizeObserver'in window)new ResizeObserver(measureScroll).observe(document.body);document.fonts?.ready.then(measureScroll);measureScroll();
const visual=document.getElementById('visual');window.addEventListener('pointerout',e=>{if(e.relatedTarget===null){for(const [k,v] of [['--rx','0deg'],['--ry','0deg'],['--px','0px'],['--py','0px']])visual.style.setProperty(k,v)}},{passive:true});
const dialog=document.getElementById('consultDialog'),close=document.getElementById('closeDialog');let closing=false;function animatedClose(e){if(!dialog.open)return;if(e)e.preventDefault();if(closing)return;if(reduced.matches){dialog.close();return}closing=true;dialog.classList.add('closing');setTimeout(()=>{if(dialog.open)dialog.close();dialog.classList.remove('closing');closing=false},190)}close.addEventListener('click',e=>{e.stopImmediatePropagation();animatedClose(e)},{capture:true});dialog.addEventListener('cancel',animatedClose);dialog.addEventListener('click',e=>{if(e.target===dialog){e.stopImmediatePropagation();animatedClose(e)}},{capture:true});dialog.addEventListener('close',()=>{dialog.classList.remove('closing');closing=false});
const themeColor=document.querySelector('meta[name=theme-color]');const updateTheme=()=>{themeColor.content=root.dataset.theme==='dark'?'#050f20':'#f3f7fd'};updateTheme();new MutationObserver(updateTheme).observe(root,{attributes:true,attributeFilter:['data-theme']});
})();
