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
  // Render the same path for motion and stills. Only the signal moves on scroll.
  const path = document.querySelector('#track');
  const signal = document.querySelector('.conduit .cursor');
  const trackLength = path?.getTotalLength();
  const stages = document.querySelectorAll('.process-steps li');
  let currentStage = -1;
  function positionSignal(progress) {
    const {x,y} = path.getPointAtLength(trackLength * progress);
    signal.setAttribute('transform', 'translate(' + x + ' ' + y + ')');
    const stage = Math.max(0, Math.min(2, Math.floor(x*3/1000)));
    if (stage !== currentStage) {
      stages[currentStage]?.classList.remove('lit-stage');
      stages[stage]?.classList.add('lit-stage');
      currentStage = stage;
    }
  }
  if (path) {
    const rings = document.querySelector('.coils');
    const fragment = document.createDocumentFragment();
    for(let i=0;i<=126;i++){
      const t = i/126;
      const {x,y} = path.getPointAtLength(trackLength*t);
      const ring = document.createElementNS('http://www.w3.org/2000/svg','ellipse');
      ring.setAttribute('rx',18+16*Math.sin(13*t)**2);
      ring.setAttribute('ry',38+17*Math.cos(21*t));
      ring.setAttribute('transform', 'translate('+x+' '+y+') rotate('+48*Math.sin(15*t)+')');
      fragment.append(ring);
    }
    rings.append(fragment);
    positionSignal(.54);
  }
  if (window.ScrollTrigger && window.gsap && path && !root.classList.contains('economy')) {
    gsap.registerPlugin(ScrollTrigger);
    gsap.matchMedia().add('(prefers-reduced-motion: no-preference)',()=>{
      // Accordion, checklists and quiz results can change the document height.
      const main = document.querySelector('main');
      let lastHeight = main.offsetHeight, refresh;
      const resize = new ResizeObserver(()=>{
        if (lastHeight === main.offsetHeight) return;
        lastHeight = main.offsetHeight;
        clearTimeout(refresh);
        refresh = setTimeout(()=>ScrollTrigger.refresh(),140);
      });
      resize.observe(main);
      const route = {p:.09};
      gsap.to(route,{
        p:.92, ease:'none', onUpdate:()=>positionSignal(route.p),
        scrollTrigger:{trigger:'.process',start:'top 88%',end:'bottom 29%',scrub:.38}
      });
      // Keep native scrolling. Each drawing separates into layers and reassembles.
      for (const art of document.querySelectorAll('.case-art')) {
        const timeline = gsap.timeline({
          defaults:{ease:'sine.inOut',duration:1},
          scrollTrigger:{trigger:art.parentElement,start:'top 97%',end:'bottom 6%',scrub:.42}
        });
        timeline.fromTo(art.querySelector('.case-face'),{x:36,y:-24},{x:0,y:0},0)
          .fromTo(art.querySelector('.accent'),{x:-25,y:24},{x:0,y:0},0)
          .fromTo(art,{rotation:-9,y:16},{rotation:0,y:0},0)
          .to(art,{rotation:6,y:-14},1)
          .to(art.querySelector('.accent'),{x:16,y:-15},1);
      }
      for(const cover of document.querySelectorAll('.chapter-cover')){
        const timeline=gsap.timeline({defaults:{ease:'none'},scrollTrigger:{
          trigger:cover,start:'top bottom',end:'bottom top',scrub:.32
        }});
        timeline.fromTo(cover.querySelector('.chapter-print'),{rotation:12,xPercent:6},{rotation:55,xPercent:-6},0)
          .fromTo(cover.querySelector('.service-icon'),{rotation:-10,yPercent:12},{rotation:10,yPercent:-10},0);
      }
      const report = document.querySelector('.report');
      const slips = report.querySelectorAll('.papers .loose');
      gsap.fromTo(slips,{x:i=>i===1?-32:32,rotation:i=>(i-1)*6},
        {x:0,rotation:0,stagger:.13,ease:'power2.out',duration:.7,
          scrollTrigger:{trigger:report,start:'top 84%',toggleActions:'play none none reverse'}});
      const fold=gsap.timeline({paused:true}).to(slips,{
        scale:.9,y:i=>(1-i)*38,rotation:i=>(i-1)*3,duration:.28,ease:'power2.in'
      });
      const switchReport=()=>report.classList.contains('sorted')?fold.play(0):fold.reverse();
      report.addEventListener('reportchange',switchReport);
      for(const [index, step] of stages.entries()){
        gsap.fromTo(step.querySelectorAll('.phase .part'),
          {x:i=>(i-1)*23, y:i=>16+i*10, rotation:i=>8-i*8, svgOrigin:'150 87'},
          {x:0,y:0,rotation:0,stagger:.15,duration:.72,ease:'power2.out',
           scrollTrigger:{trigger:step,start:'top '+(93-index*3)+'%',end:'center 52%',scrub:.4}});
      }
      const card=document.querySelector('.experience');
      gsap.fromTo(card.querySelector('.emblem'),{rotation:-18,scale:.82},
        {scale:1,rotation:5,scrollTrigger:{trigger:card,start:'top 94%',end:'center 43%',scrub:.4}});
      return ()=>{
        resize.disconnect();
        clearTimeout(refresh);
        report.removeEventListener('reportchange',switchReport);
        positionSignal(.54);
      };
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
          else if(target.matches('.scheme')){
            animate(target.querySelectorAll('.data text'),{y:10});
            animate(target.querySelectorAll('.pen circle'),{y:-15});
          }
          else if(target.matches('.service-steps')) animate(target.querySelectorAll('li > div'),{x:22});
          else animate(target.querySelectorAll('.step-index'), {y:18,rotation:-18});
        }
      },{threshold:.18});
      document.querySelectorAll('.prop,.service-object,.service-icon,.process-steps,.service-steps,.scheme').forEach(el=>observer.observe(el));
      document.querySelectorAll('[data-pick-workflow],.chapter-cover').forEach(el=>{
        on(el,'click',()=>fan(el));
        on(el,'pointerenter',e=>{if(e.pointerType==='mouse')fan(el)});
      });
      const quiz = document.querySelector('#chooseOptions .options');
      const changes = new MutationObserver(()=>animate(quiz.children,{x:16}));
      if (quiz) changes.observe(quiz,{childList:true});
      on(document.getElementById('report'),'reportchange',()=>{
        animate(document.querySelectorAll('.report.sorted .balance'),{x:-18});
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
