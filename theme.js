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
    theme.setAttribute('aria-label',theme.title);
    color.content = dark ? '#081229' : '#f4f8ff';
    icon.innerHTML = dark
      ? '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M4.9 4.9l1.5 1.5m11.2 11.2 1.5 1.5m0-14.2-1.5 1.5M6.4 17.6l-1.5 1.5"/>'
      : '<path d="M20.5 15.4A8.8 8.8 0 0 1 8.6 3.5a8.8 8.8 0 1 0 11.9 11.9Z"/>';
  }
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const canAnimate = () => !reduce.matches && !root.classList.contains('economy');
  let desiredTheme=root.dataset.theme,activeTransition=null;
  function toggle() {
    explicit = true;
    // Save before the asynchronous transition, even if navigation interrupts it.
    const next = desiredTheme === 'dark' ? 'light' : 'dark';
    desiredTheme=next;
    try { localStorage.setItem('buh-theme', next); } catch {}
    function apply() {
      root.dataset.theme = desiredTheme;
      showTheme();
    }
    if(activeTransition){activeTransition.skipTransition?.();activeTransition=null;apply();return}
    if(canAnimate() && document.startViewTransition){
      try{
        const transition=document.startViewTransition(apply);
        activeTransition=transition;
        transition.finished.catch(()=>{}).finally(()=>{if(activeTransition===transition)activeTransition=null});
        transition.ready.catch(()=>{});
        transition.updateCallbackDone.catch(()=>{});
      }catch{apply()}
    }else apply();
  }
  theme.addEventListener('click', toggle);
  system.addEventListener?.('change', event => {
    if (explicit) return;
    root.dataset.theme = desiredTheme = event.matches ? 'dark' : 'light';
    showTheme();
  });
  navigator.connection?.addEventListener?.('change', () => {
    root.classList.toggle('economy', navigator.connection.saveData === true);
  });
  showTheme();
  // Motion has one owner per element. No animation modifies layout or hides
  // essential text; authored artwork enters once, controls respond to actions.
  const liveAnimations=new Map();
  if(typeof root.animate==='function')root.dataset.motionEngine='native';
  const fine=matchMedia('(hover: hover) and (pointer: fine)');
  const narrow=matchMedia('(max-width: 900px)');
  const allowed=()=>canAnimate()&&!document.hidden;
  const EASE='cubic-bezier(.16,1,.3,1)';
  function animate(el,frames,options={}){
    if(!el||!allowed()||typeof el.animate!=='function')return;
    liveAnimations.get(el)?.cancel();
    try{
      const motion=el.animate(frames,{duration:420,easing:EASE,fill:'none',...options});
      liveAnimations.set(el,motion);
      const release=()=>{if(liveAnimations.get(el)===motion)liveAnimations.delete(el)};
      motion.onfinish=release;motion.oncancel=release;
    }catch{/* Final authored state is already visible. */}
  }
  function stopMotion(){for(const motion of liveAnimations.values())motion.cancel();liveAnimations.clear()}
  function lift(el,offset=8,duration=420,delay=0){
    animate(el,[{translate:'0 '+offset+'px',opacity:.72},{translate:'0 0',opacity:1}],{duration,delay,fill:'backwards'});
  }
  // Draw only actual solid diagram paths; preserve dashed "unmatched" semantics.
  function trace(el,index){
    if(typeof el.getTotalLength!=='function')return;
    let length;try{length=el.getTotalLength()}catch{return}
    if(!Number.isFinite(length)||length<=0)return;
    const dash=length+' '+length;
    animate(el,[{strokeDasharray:dash,strokeDashoffset:String(length),opacity:.65},
      {strokeDasharray:dash,strokeDashoffset:'0',opacity:1}],
      {duration:420+Math.min(index,4)*38,delay:Math.min(index,5)*48,fill:'backwards'});
  }
  function reveal(target){
    if(target.matches('.chapter-cover')){
      const icon=target.querySelector('.service-icon');
      animate(icon,[{translate:'0 12px',rotate:'-6deg',scale:'.96',opacity:.85},{translate:'0 0',rotate:'0deg',scale:'1',opacity:1}],{duration:680});
      animate(target.querySelector('.chapter-print'),[{opacity:.12},{opacity:'.33'}],{duration:520});
    }else if(target.matches('.scheme')){
      target.querySelectorAll('path.ink:not(.dash),.pen path').forEach(trace);
      target.querySelectorAll('.data text').forEach((el,i)=>animate(el,[{opacity:.55},{opacity:1}],{duration:300,delay:Math.min(i,5)*32}));
    }else if(target.matches('.case-art')){
      animate(target,[{translate:'0 12px',rotate:'-5deg',scale:'.97'},{translate:'0 0',rotate:'0deg',scale:'1'}],{duration:640});
      target.querySelectorAll('.case-face,.accent').forEach((el,i)=>animate(el,[{opacity:.45},{opacity:1}],{duration:430,delay:i*65}));
    }else if(target.matches('.phase')){
      target.querySelectorAll('.part').forEach((el,i)=>animate(el,[{opacity:.5},{opacity:1}],{duration:440,delay:i*90,fill:'backwards'}));
    }else{
      // Do not overwrite pre-existing SVG group transform attributes.
      target.querySelectorAll('.leaf').forEach((el,i)=>animate(el,[{opacity:.48},{opacity:1}],{duration:390,delay:Math.min(i,5)*42,fill:'backwards'}));
      animate(target,[{translate:'0 10px',scale:'.97'},{translate:'0 0',scale:'1'}],{duration:600});
    }
  }
  if('IntersectionObserver' in window){
    const observer=new IntersectionObserver(entries=>{
      for(const entry of entries){
        if(!entry.isIntersecting)continue;
        observer.unobserve(entry.target);
        if(allowed())reveal(entry.target);
      }
    },{threshold:.18});
    document.querySelectorAll('.chapter-cover,.scheme,.case-art,.phase,.prop,.service-object,.emblem').forEach(el=>observer.observe(el));
  }
  // Hover light uses a single queued frame for the actual hovered control.
  let hoverFrame=0,hoverTarget=null,hoverPoint=null;
  function clearHover(){
    if(hoverFrame)cancelAnimationFrame(hoverFrame);
    hoverFrame=0;
    hoverTarget?.style.removeProperty('--light-x');
    hoverTarget?.style.removeProperty('--light-y');
    hoverTarget=null;
  }
  for(const control of document.querySelectorAll('.btn,.icon-btn,.share-service,.workflow-tabs button')){
    control.addEventListener('pointermove',event=>{
      if(!fine.matches||event.pointerType!=='mouse'||!allowed())return;
      if(hoverTarget!==control){clearHover();hoverTarget=control}
      hoverPoint={x:event.clientX,y:event.clientY};
      if(hoverFrame)return;
      hoverFrame=requestAnimationFrame(()=>{
        hoverFrame=0;
        if(!hoverTarget||!allowed())return;
        const bounds=hoverTarget.getBoundingClientRect();
        hoverTarget.style.setProperty('--light-x',hoverPoint.x-bounds.left+'px');
        hoverTarget.style.setProperty('--light-y',hoverPoint.y-bounds.top+'px');
      });
    });
    control.addEventListener('pointerleave',()=>{if(hoverTarget===control)clearHover()});
  }
  // A finite path sample table replaces repeated SVG geometry calculations.
  // The process signal follows reading progress, with native scrolling on iOS.
  const path=document.querySelector('#track');
  const signal=document.querySelector('.conduit .cursor');
  const rings=document.querySelector('.coils');
  const process=document.querySelector('.process');
  const stages=Array.from(document.querySelectorAll('.process-steps li'));
  let points=[],routeFrame=0,routeVisible=false,stageIndex=-1,previousPoint=-1;
  const SAMPLE_COUNT=144;
  function drawRoute(){
    routeFrame=0;
    if(!routeVisible||!points.length||!allowed())return;
    const r=process.getBoundingClientRect();
    const vh=innerHeight;
    const progress=Math.max(0,Math.min(1,(vh*.78-r.top)/(Math.max(r.height,1)+vh*.30)));
    const sample=progress*SAMPLE_COUNT;
    const quantized=Math.round(sample*32)/32;
    // Mobile stages are stacked: select the one currently crossing the reading line.
    let index=Math.min(stages.length-1,Math.floor(progress*stages.length));
    if(narrow.matches){
      index=0;
      const readingLine=vh*.52;
      stages.forEach((stage,i)=>{if(stage.getBoundingClientRect().top<=readingLine)index=i});
    }
    if(quantized!==previousPoint){
      const i=Math.floor(quantized),f=quantized-i;
      const a=points[i],b=points[Math.min(SAMPLE_COUNT,i+1)];
      const x=a.x+(b.x-a.x)*f,y=a.y+(b.y-a.y)*f;
      signal.setAttribute('transform','translate('+x.toFixed(2)+' '+y.toFixed(2)+')');
      previousPoint=quantized;
    }
    if(index!==stageIndex){
      stages[stageIndex]?.classList.remove('lit-stage');
      stages[index]?.classList.add('lit-stage');stageIndex=index;
    }
  }
  function scheduleRoute(){if(!routeFrame&&routeVisible&&allowed())routeFrame=requestAnimationFrame(drawRoute)}
  function resetRoute(){
    if(routeFrame)cancelAnimationFrame(routeFrame);routeFrame=0;
    if(points.length){const p=points[Math.round(SAMPLE_COUNT*.5)];signal.setAttribute('transform','translate('+p.x+' '+p.y+')')}
    previousPoint=-1;stages[stageIndex]?.classList.remove('lit-stage');stageIndex=-1;
  }
  function buildRoute(){
    if(!path||!signal||!rings||!process||!stages.length)return;
    try{
      const length=path.getTotalLength();
      if(!Number.isFinite(length)||length<=0)return;
      points=Array.from({length:SAMPLE_COUNT+1},(_,i)=>path.getPointAtLength(length*i/SAMPLE_COUNT));
      const count=narrow.matches?54:90;
      const fragment=document.createDocumentFragment();
      for(let i=0;i<=count;i++){
        const t=i/count,p=points[Math.round(t*SAMPLE_COUNT)];
        const ring=document.createElementNS('http://www.w3.org/2000/svg','ellipse');
        ring.setAttribute('rx',18+16*Math.sin(13*t)**2);
        ring.setAttribute('ry',38+17*Math.cos(21*t));
        ring.setAttribute('transform','translate('+p.x+' '+p.y+') rotate('+48*Math.sin(15*t)+')');
        fragment.append(ring);
      }
      rings.replaceChildren(fragment);resetRoute();scheduleRoute();
    }catch{/* Static authored SVG path remains. */}
  }
  if(path&&signal&&rings&&process){
    buildRoute();
    if('IntersectionObserver' in window)new IntersectionObserver(([entry])=>{
      routeVisible=entry.isIntersecting;
      if(routeVisible)scheduleRoute();else if(routeFrame){cancelAnimationFrame(routeFrame);routeFrame=0}
    }).observe(process);
    else {routeVisible=true;scheduleRoute()}
    window.addEventListener('scroll',scheduleRoute,{passive:true});
    window.addEventListener('resize',scheduleRoute,{passive:true});
    narrow.addEventListener?.('change',buildRoute);
  }
  // Report state changes are interruptible; no second timeline owns the rows.
  const report=document.getElementById('report');
  report?.addEventListener('reportchange',()=>{
    const sorted=report.classList.contains('sorted');
    const incoming=report.querySelectorAll(sorted?'.summary-print .balance':'.papers .loose');
    incoming.forEach((row,i)=>lift(row,sorted?9:5,sorted?340:280,i*48));
    if(sorted)animate(report.querySelector('.total b'),[{opacity:.55,scale:'.96'},{opacity:1,scale:'1'}],{duration:360,delay:110});
  });
  const quiz=document.getElementById('quiz');
  const options=quiz?.querySelector('.options');
  const result=document.getElementById('chooserResult');
  if(quiz&&options&&'MutationObserver' in window){
    const observer=new MutationObserver(()=>{
      if(quiz.hidden||!allowed())return;
      const bounds=quiz.getBoundingClientRect();
      if(bounds.bottom<0||bounds.top>innerHeight)return;
      const direction=quiz.dataset.direction==='back'?-1:1;
      animate(quiz.querySelector('#promptTitle'),[{translate:(direction*7)+'px 0',opacity:.75},{translate:'0 0',opacity:1}],{duration:220});
      Array.from(options.children).forEach((el,i)=>animate(el,[{translate:(direction*9)+'px 0',opacity:.75},{translate:'0 0',opacity:1}],{duration:260,delay:Math.min(i,5)*24,fill:'backwards'}));
    });
    observer.observe(options,{childList:true});
    if(result)new MutationObserver(()=>{
      if(!result.hidden)lift(result,8,340);
    }).observe(result,{attributes:true,attributeFilter:['hidden']});
  }
  for(const details of document.querySelectorAll('.faq-card details,.checklists details,.service-faq details,.work-contents,.service-draft')){
    details.addEventListener('toggle',()=>{
      if(!details.open)return;
      Array.from(details.children).filter(el=>el.tagName!=='SUMMARY').forEach(el=>lift(el,-4,240));
    });
  }
  const motionPreference=()=>{
    if(!allowed()){stopMotion();clearHover();resetRoute()}
    else scheduleRoute();
  };
  reduce.addEventListener?.('change',motionPreference);
  fine.addEventListener?.('change',clearHover);
  document.addEventListener('visibilitychange',motionPreference);
  new MutationObserver(motionPreference).observe(root,{attributes:true,attributeFilter:['class']});
  window.addEventListener('pageshow',motionPreference);
  // Lens normals for the capsule's curved edges. Safari uses the regular blur.
  const bar = document.querySelector('.topbar');
  if (bar && fine.matches && /Chrome\//.test(navigator.userAgent) && 'ResizeObserver' in window &&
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
    let oldW=0,oldH=0;
    function shape() {
      if(!allowed()){delete root.dataset.optics;return}
      const w=Math.round(bar.offsetWidth/2),h=Math.round(bar.offsetHeight/2);
      if(!w||!h||!ctx)return;
      if(w===oldW&&h===oldH){root.dataset.optics='';return}
      canvas.width=w;canvas.height=h;oldW=w;oldH=h;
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
    reduce.addEventListener?.('change',shape);
    new MutationObserver(shape).observe(root,{attributes:true,attributeFilter:['class']});
    document.addEventListener('visibilitychange',shape);
  }
})();
