(() => {
  'use strict';
  const root = document.documentElement;
  const theme = document.getElementById('theme');
  const icon = document.getElementById('themeIcon');
  const color = document.querySelector('meta[name=theme-color]');
  const system = matchMedia('(prefers-color-scheme: dark)');
  let explicit = false;
  try { explicit = ['light', 'dark'].includes(localStorage.getItem('buh-theme')); } catch {}

  function showTheme() {
    const dark = root.dataset.theme === 'dark';
    theme.setAttribute('aria-pressed', String(dark));
    theme.title = dark ? 'Включить светлую тему' : 'Включить тёмную тему';
    color.content = dark ? '#081229' : '#f4f8ff';
    icon.innerHTML = dark
      ? '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M4.9 4.9l1.5 1.5m11.2 11.2 1.5 1.5m0-14.2-1.5 1.5M6.4 17.6l-1.5 1.5"/>'
      : '<path d="M20.5 15.4A8.8 8.8 0 0 1 8.6 3.5a8.8 8.8 0 1 0 11.9 11.9Z"/>';
  }
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const canAnimate = () => !reduce.matches && !root.classList.contains('economy');
  function toggle() {
    explicit = true;
    // Save before the asynchronous transition, even if navigation interrupts it.
    const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('buh-theme', next); } catch {}
    function apply() {
      root.dataset.theme = next;
      showTheme();
    }
    if (canAnimate() && document.startViewTransition) document.startViewTransition(apply);
    else apply();
  }
  theme.addEventListener('click', toggle);
  system.addEventListener?.('change', event => {
    if (explicit) return;
    root.dataset.theme = event.matches ? 'dark' : 'light';
    showTheme();
  });
  navigator.connection?.addEventListener?.('change', () => {
    root.classList.toggle('economy', navigator.connection.saveData === true);
  });
  showTheme();
  // Paint only the control under the pointer, at most once per frame.
  for (const control of document.querySelectorAll('.btn,.icon-btn,.share-service,.workflow-tabs button')) {
    let queue;
    control.addEventListener('pointermove', event => {
      if (event.pointerType !== 'mouse' || !canAnimate()) return;
      cancelAnimationFrame(queue);
      queue = requestAnimationFrame(() => {
        const rect = control.getBoundingClientRect();
        control.style.setProperty('--light-x',event.clientX - rect.left + 'px');
        control.style.setProperty('--light-y',event.clientY - rect.top + 'px');
      });
    });
    control.addEventListener('pointerleave', () => {
      cancelAnimationFrame(queue);
      control.style.removeProperty('--light-x');
      control.style.removeProperty('--light-y');
    });
  }
  // Only decorative layers and user-initiated transitions move. Text starts visible.
  if (window.gsap && 'IntersectionObserver' in window && !root.classList.contains('economy')) {
    const media = gsap.matchMedia();
    media.add('(prefers-reduced-motion: no-preference)', () => {
      const events = new AbortController();
      const on = (el, type, fn) => el?.addEventListener(type, fn, {signal:events.signal});
      const motion = new Set();
      function animate(items, from) {
        if (!items.length) return;
        const tween = gsap.fromTo(items, from, {
          x:0, y:0, rotation:0, duration:.62, stagger:.048,
          ease:'power3.out', overwrite:'auto', clearProps:'transform',
          onComplete:()=>motion.delete(tween)
        });
        motion.add(tween);
      }
      function fan(el) {
        animate(el.querySelectorAll('.leaf'), {
          y:i=>-6*i, x:i=>4*i, rotation:i=>i*2.7, svgOrigin:'100 100'
        });
      }
      const observer = new IntersectionObserver(entries=>{
        for (const {target,isIntersecting} of entries) {
          if (!isIntersecting) continue;
          observer.unobserve(target);
          if (target.matches('svg')) fan(target);
          else animate(target.querySelectorAll('.step-index'), {y:18,rotation:-18});
        }
      },{threshold:.18});
      document.querySelectorAll('.prop,.service-object,.service-icon,.process-steps').forEach(el=>observer.observe(el));
      document.querySelectorAll('[data-pick-workflow],.work-summary').forEach(el=>{
        on(el,'click',()=>fan(el));
        on(el,'pointerenter',e=>{if(e.pointerType==='mouse')fan(el)});
      });
      const quiz = document.querySelector('#chooseOptions .options');
      const changes = new MutationObserver(()=>animate(quiz.children,{x:16}));
      if (quiz) changes.observe(quiz,{childList:true});
      on(document.getElementById('sortPapers'),'click',()=>{
        const report=document.querySelector('.report');
        animate(report.querySelectorAll(report.classList.contains('sorted')?'.balance':'.loose'),{x:-18});
      });
      document.querySelectorAll('.faq-card details,.checklists details,.service-faq details').forEach(el=>{
        on(el,'toggle',()=>{if(el.open)animate(el.querySelectorAll(':scope > :not(summary)'),{y:-9})});
      });
      return ()=>{
        events.abort();
        observer.disconnect();
        changes.disconnect();
        motion.forEach(t=>t.progress(1));
      };
    });
  }
  // Lens normals for the capsule's curved edges. Safari uses the regular blur.
  const bar = document.querySelector('.topbar');
  if (bar && /Chrome\//.test(navigator.userAgent) && 'ResizeObserver' in window &&
      CSS.supports('backdrop-filter','url(#glass-edge)') && !root.classList.contains('economy')) {
    const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
    svg.setAttribute('aria-hidden','true');
    svg.setAttribute('width','0');
    svg.setAttribute('height','0');
    svg.style.position = 'absolute';
    svg.innerHTML = '<filter id="glass-edge" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feImage result="lens" preserveAspectRatio="none"/><feDisplacementMap in="SourceGraphic" in2="lens" scale="25" xChannelSelector="R" yChannelSelector="G"/></filter>';
    document.body.append(svg);
    const map = svg.querySelector('feImage');
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    function shape() {
      const w = canvas.width = Math.round(bar.offsetWidth/2);
      const h = canvas.height = Math.round(bar.offsetHeight/2);
      if (!w || !h || !ctx) return;
      const pixels = ctx.createImageData(w,h);
      const r = h/2;
      for(let y=0;y<h;y++) for(let x=0;x<w;x++){
        const dx = x - Math.max(r,Math.min(w-r,x)), dy = y-r;
        const d = Math.hypot(dx,dy);
        const strength = 112*Math.pow(Math.max(0,1-Math.abs(r-d-1)/7),2)/Math.max(d,1);
        const i = 4*(y*w+x);
        pixels.data[i] = 128-dx*strength;
        pixels.data[i+1] = 128-dy*strength;
        pixels.data[i+3] = 255;
      }
      ctx.putImageData(pixels,0,0);
      map.setAttribute('href',canvas.toDataURL());
      root.dataset.optics = '';
    }
    let timer;
    new ResizeObserver(()=>{clearTimeout(timer);timer=setTimeout(shape,120)}).observe(bar);
  }
})();
