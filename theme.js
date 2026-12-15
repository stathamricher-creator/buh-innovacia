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
    // A whole-document snapshot is expensive on long service pages.
    // Keep the immediate theme commit; the authored glass surfaces stay intact.
    if(document.body.classList.contains('service-page')){
      // Service controls already suppress theme-color transitions in CSS.
      // Avoid two extra root class invalidations and MutationObserver sweeps.
      apply();
      return;
    }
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
  // Below-fold rendering containment: preserve measured intrinsic block sizes,
  // never hide content from the DOM or tab order. Unsupported engines do nothing.
  if(document.body.classList.contains('service-page')&&CSS.supports('content-visibility','auto')&&CSS.supports('contain-intrinsic-block-size','auto 100px')){
    const sections=[...document.querySelectorAll('.service-page-main>:is(.service-map,.service-page-section),.service-page>.footer')];
    let scheduled=0,printing=false;
    const unprime=()=>{
      cancelAnimationFrame(scheduled);scheduled=0;
      for(const section of sections){section.removeAttribute('data-oi-deferred');section.removeAttribute('data-oi-measure');section.removeAttribute('data-oi-layout-checked');section.style.removeProperty('--oi-intrinsic-block')}
    };
    const prime=()=>{
      scheduled=0;if(printing||document.hidden)return;
      // Compare real contained geometry before culling.
      const original=sections.map(section=>section.getBoundingClientRect().height);
      for(const section of sections)section.setAttribute('data-oi-measure','');
      const contained=sections.map(section=>{
        const c=getComputedStyle(section),r=section.getBoundingClientRect();
        const nonContent=['paddingTop','paddingBottom','borderTopWidth','borderBottomWidth'].reduce((sum,key)=>sum+(parseFloat(c[key])||0),0);
        return {height:r.height,content:Math.max(1,r.height-nonContent)};
      });
      sections.forEach((section,i)=>{
        section.removeAttribute('data-oi-measure');
        // Multi-row steps/cases have already exhibited late wrap/height changes
        // in more than one profile/viewport. Keep their native flow everywhere.
        // The other sections still use the measured intrinsic-size gate.
        // The registration map's mobile layout can also reflow by 24px after
        // a theme change in WebKit. Keep its actual geometry, not a stale placeholder.
        const mobileRegistrationMap=document.body.dataset.profile==='reg'&&
          matchMedia('(max-width:900px)').matches&&section.matches('.service-map');
        const mismatch=section.id==='service-steps'||section.id==='service-cases'||mobileRegistrationMap;
        const safe=!mismatch&&Math.abs(original[i]-contained[i].height)<=2&&contained[i].content>1;
        section.dataset.oiLayoutChecked=safe?'deferred':'native';
        if(!safe)return;
        section.style.setProperty('--oi-intrinsic-block',contained[i].content.toFixed(2)+'px');
        section.setAttribute('data-oi-deferred','');
      });
    };
    const schedule=()=>{unprime();scheduled=requestAnimationFrame(prime)};
    const initial=()=>{if(!scheduled)scheduled=requestAnimationFrame(prime)};
    if(document.readyState==='complete')document.fonts.ready.then(initial);else window.addEventListener('load',()=>document.fonts.ready.then(initial),{once:true});
    window.addEventListener('resize',schedule,{passive:true});
    window.addEventListener('beforeprint',()=>{printing=true;unprime()});
    window.addEventListener('afterprint',()=>{printing=false;schedule()});
    window.addEventListener('pagehide',unprime);
    window.addEventListener('pageshow',initial);
    document.addEventListener('visibilitychange',()=>{if(!document.hidden&&!sections.some(s=>s.hasAttribute('data-oi-deferred')))initial()});
  }
  // Motion has one owner per element. No animation modifies layout or hides
  // essential text; authored artwork enters once, controls respond to actions.
  const liveAnimations=new Map();
  if(typeof root.animate==='function')root.dataset.motionEngine='native';
  const fine=matchMedia('(hover: hover) and (pointer: fine)');
  const narrow=matchMedia('(max-width: 900px)');
  const forced=matchMedia('(forced-colors: active)');
  const allowed=()=>canAnimate()&&!document.hidden&&!forced.matches;
  const EASE='cubic-bezier(.16,1,.3,1)';
  const TIME=Object.freeze({feedback:150,step:240,arrival:440,acknowledge:300});
  function animate(el,frames,options={}){
    if(!el||!allowed()||typeof el.animate!=='function')return;
    liveAnimations.get(el)?.cancel();
    try{
      const motion=el.animate(frames,{duration:TIME.arrival,easing:EASE,fill:'none',...options});
      liveAnimations.set(el,motion);
      // Every effect is finite. A stalled native timeline must not hold an old pose.
      const deadline=(options.duration??TIME.arrival)+(options.delay??0)+160;
      const timer=setTimeout(()=>{if(liveAnimations.get(el)===motion)settle()},deadline);
      const release=()=>{clearTimeout(timer);if(liveAnimations.get(el)===motion)liveAnimations.delete(el)};
      // Explicitly remove finished effects as well as stalled ones. WebKit can
      // retain a composited keyframe after the native timeline reports finished.
      function settle(){
        release();
        motion.onfinish=null;
        motion.oncancel=null;
        motion.cancel();
        if(motion.effect)motion.effect=null;
      }
      motion.onfinish=settle;motion.oncancel=release;
    }catch{/* Final authored state is already visible. */}
  }
  function stopMotion(){stopCashflow();stopHero?.();for(const motion of liveAnimations.values())motion.cancel();liveAnimations.clear()}
  function cancelTargets(targets){for(const el of targets)liveAnimations.get(el)?.cancel()}
  function cancelWithin(scope){
    if(!scope)return;
    for(const [el,motion] of liveAnimations)if(el===scope||scope.contains?.(el))motion.cancel();
  }
  function inView(el){
    if(!el)return false;
    const r=el.getBoundingClientRect();
    return r.bottom>0&&r.top<innerHeight&&r.width>0&&r.height>0;
  }
  function lift(el,offset=8,duration=420,delay=0){
    animate(el,[{translate:'0 '+offset+'px',opacity:.72},{translate:'0 0',opacity:1}],{duration,delay,fill:'backwards'});
  }
  // Chapter 1: a restrained one-shot editorial entrance, not a second hero loop.
  // Never hide copy, wait on fonts, animate the canvas or intercept scrolling.
  // A single short requestAnimationFrame clock for editorial copy avoids
  // WebKit's stale WAAPI compositing state. The Canvas scene is independent.
  let stopHero=null;
  function enterHero(){
    const hero=document.querySelector('.home-page .hero-copy');
    if(!hero||hero.dataset.entrance)return;
    hero.dataset.entrance='settled';
    if(!allowed()||location.hash||window.scrollY>80)return;
    const tracks=[
      {el:hero.querySelector('h1'),offset:10,opacity:.88,duration:540,delay:0},
      {el:hero.querySelector('.lead'),offset:8,opacity:.9,duration:410,delay:100},
      {el:hero.querySelector('.actions'),offset:6,opacity:.94,duration:360,delay:170}
    ];
    if(tracks.some(t=>!t.el))return;
    const started=performance.now();
    const props=['transform','opacity'];
    for(const t of tracks)t.original=props.map(k=>[k,t.el.style.getPropertyValue(k),t.el.style.getPropertyPriority(k)]);
    let frame=0,timer=0;
    function finish(){
      cancelAnimationFrame(frame);clearTimeout(timer);
      for(const t of tracks)for(const [k,v,priority] of t.original){
        if(v)t.el.style.setProperty(k,v,priority);else t.el.style.removeProperty(k);
      }
      hero.dataset.entrance='settled';
      stopHero=null;
    }
    function draw(now){
      if(!allowed()||now-started>=540){finish();return}
      for(const t of tracks){
        const x=Math.min(1,Math.max(0,(now-started-t.delay)/t.duration));
        // Avoid redundant style invalidations for waiting/finished tracks.
        if(t.progress===x)continue;
        t.progress=x;
        // A decelerating, non-overshooting editorial arrival.
        const eased=1-Math.pow(1-x,4);
        t.el.style.setProperty('transform','translateY('+(t.offset*(1-eased))+'px)');
        t.el.style.setProperty('opacity',String(t.opacity+(1-t.opacity)*eased));
      }
      frame=requestAnimationFrame(draw);
    }
    hero.dataset.entrance='running';
    stopHero=finish;
    timer=setTimeout(finish,700);
    draw(started);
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
  enterHero();
  // Transparent Cycles layers. Keep the complete vector illustration until
  // decoding succeeds, including when a browser blocks or skips the download.
  const svgNode=(name,attrs)=>{
    const node=document.createElementNS('http://www.w3.org/2000/svg',name);
    for(const [key,value] of Object.entries(attrs))node.setAttribute(key,value);
    return node;
  };
  function spin(strip){
    // Frame 23 is the resting pose, also restored on interruption.
    animate(strip,[{transform:'translateX(2300px)'},{transform:'translateX(0px)'}],
      {duration:770,easing:'steps(23,end)',fill:'backwards',delay:90});
  }
  async function mountPlate(host){
    const kind=host.dataset.studio;
    const turn=kind==='seal'||kind==='approval';
    if(turn&&!canAnimate())return;
    const bitmap=new Image();
    bitmap.src=host.dataset.src;
    try{await bitmap.decode()}catch{return}
    if(turn&&(!canAnimate()||bitmap.naturalWidth!==24*bitmap.naturalHeight))return;
    const layer=svgNode('g',{class:kind==='board'?'finance-piece finance-shell':kind==='dates'?'studio-piece studio-calendar-days':'studio-turn'});
    if(turn){
      const size=kind==='seal'?86:108;
      const frame=svgNode('svg',{x:(kind==='seal'?0:279)-size/2,y:(kind==='seal'?0:239)-size/2,width:size,height:size,viewBox:'0 0 100 100',overflow:'hidden'});
      frame.append(svgNode('image',{class:'turn-strip',href:bitmap.src,x:-2300,y:0,width:2400,height:100}));
      layer.append(frame);
    }else{
      const board=kind==='board';
      layer.append(svgNode('image',{href:bitmap.src,x:board?1:24,y:board?2:-2,width:board?350:228,height:board?245:198.26}));
      const label=svgNode('g',{class:'studio-art-label',transform:board?'translate(51 76) rotate(-6)':'translate(70 84) rotate(-6)',fill:board?'#eff8ff':'#183966','font-size':board?14:11,'font-weight':610});
      (board?['Финансовый модуль']:['Пн','Вт','Ср','Чт','Пт']).forEach((value,i)=>{
        const text=svgNode('text',{x:i*31.5,y:0,'text-anchor':board?'start':'middle'});
        text.textContent=value;
        label.append(text);
      });
      layer.append(label);
    }
    host.removeAttribute('transform');
    host.replaceChildren(layer);
    host.dataset.ready='true';
    if(turn&&host.dataset.revealed&&allowed()){
      const box=host.getBoundingClientRect();
      if(box.bottom>0&&box.top<innerHeight)spin(host.querySelector('.turn-strip'));
    }
  }
  if('IntersectionObserver' in window&&!navigator.connection?.saveData&&!forced.matches){
    const preload=new IntersectionObserver(entries=>{
      for(const {target,isIntersecting} of entries)if(isIntersecting){
        preload.unobserve(target);
        target.querySelectorAll('[data-studio]').forEach(mountPlate);
      }
    },{rootMargin:'500px 0px'});
    // WebKit can report an empty intersection for an internal SVG group.
    // Observe the HTML container with a layout box instead.
    document.querySelectorAll('.finance-object,.process-steps li,.delivery-stage').forEach(node=>{
      if(!node.querySelector('.oi-native-art,.oi-finance-native')&&node.querySelector('[data-studio]'))preload.observe(node);
    });
  }
  // Each object is assembled from cropped Cycles passes. The diagram and
  // service links remain HTML, with the original vector marks as the fallback.
  const plates={
    "acc": "./media/prism-acc.webp?v=4386f3fd9681",
    "hr": "./media/prism-hr.webp?v=f54c2935ea65",
    "management": "./media/prism-management.webp?v=3cd7a87eb1d9",
    "restore": "./media/prism-restore.webp?v=e39bf381833c",
    "reg": "./media/prism-reg.webp?v=133f7806345d",
    "tabs": "./media/prism-tabs.webp?v=adcee6246c45"
};
  const retinaPlates={
    "acc": "./media/retina-acc.webp?v=af61fee4fdd4",
    "hr": "./media/retina-hr.webp?v=d8ac291b1dca",
    "management": "./media/retina-management.webp?v=115d6b4f52b8",
    "restore": "./media/retina-restore.webp?v=d4c91858d380",
    "reg": "./media/retina-reg.webp?v=f210faac3337"
  };
  const counts={acc:2,hr:4,management:6,restore:2,reg:3};
  function playObject(svg,key){
    if(!allowed()||!inView(svg))return;
    const layers=[...svg.querySelectorAll('.product-part')];
    cancelTargets(layers);
    // One finite composited movement on touch; preserve all raster passes and artwork.
    if(!fine.matches&&narrow.matches){
      animate(svg,[{translate:'0 16px',scale:'.93',opacity:.88},{translate:'0 -2px',scale:'1.01',opacity:1,offset:.72},{translate:'0 0',scale:'1',opacity:1}],{duration:720});
      return;
    }
    // Individual transform properties leave each authored CSS transform intact.
    const rest={translate:'0 0',rotate:'0deg',scale:'1',opacity:1};
    function move(index,first,duration,delay=0){
      animate(layers[index],[{...rest,...first},rest],{duration,delay,fill:'backwards',easing:EASE});
    }
    if(key==='acc'){
      move(0,{translate:'0 9px',rotate:'-5deg',opacity:.8},540);
      move(1,{translate:'0 -8px',scale:'.88',opacity:.85},340,270);
    }else if(key==='hr'){
      move(1,{translate:'-12px 14px',opacity:.75},560);
      move(2,{translate:'10px 12px',opacity:.75},560,65);
      move(3,{translate:'0 8px',scale:'.96 .88'},430,160);
    }else if(key==='management'){
      for(let k=1;k<=4;k++)move(k,{scale:'1 .12',opacity:.65},510,65*k);
      move(5,{translate:'-12px 8px',opacity:.7},410,330);
    }else if(key==='restore'){
      move(0,{rotate:'-5deg',scale:'.96',opacity:.8},530);
      move(1,{translate:'-12px -8px',scale:'.9',opacity:.75},510,120);
    }else if(key==='reg'){
      move(2,{translate:'9px -16px',rotate:'5deg'},540,70);
      move(1,{scale:'.92',opacity:.72},280,360);
    }
  }
  function tile(url,count,i){
    const viewport=svgNode('svg',{width:204,height:204,y:1,viewBox:'0 '+204*i+' 204 204',overflow:'hidden'});
    viewport.append(svgNode('image',{href:url,width:204,height:204*count}));
    return viewport;
  }
  async function loadObject(container,key){
    const svg=container.querySelector('svg.service-icon,svg.service-object,svg.prop.folder');
    if(!svg||!counts[key])return;
    // Large service-page art alone needs the higher pixel density.
    // The landing and low-density displays retain lightweight atlases.
    const large=svg.matches('.service-object')&&
      svg.getBoundingClientRect().width*Math.min(window.devicePixelRatio||1,2.25)>512;
    const img=new Image();
    img.src=large?retinaPlates[key]:plates[key];
    try{await img.decode()}catch{
      if(!large)return;
      img.src=plates[key];
      try{await img.decode()}catch{return}
    }
    if(img.naturalHeight!==img.naturalWidth*counts[key])return;
    svg.dataset.productResolution=String(img.naturalWidth);
    const layers=Array.from({length:counts[key]},(_,i)=>{
      const part=svgNode('g',{class:'product-part'});
      part.append(tile(img.src,counts[key],i));
      return part;
    });
    svg.replaceChildren(...layers);
    svg.dataset.product=key;
    if(container.dataset.productVisible)playObject(svg,key);
  }
  if('IntersectionObserver' in window&&!forced.matches&&!navigator.connection?.saveData){
    const keys=new Map();
    const prepare=new IntersectionObserver(entries=>{
      for(const {target,isIntersecting} of entries)if(isIntersecting){
        prepare.unobserve(target);
        loadObject(target,keys.get(target));
      }
    },{rootMargin:'440px 0px'});
    const present=new IntersectionObserver(entries=>{
      for(const {target,isIntersecting} of entries)if(isIntersecting){
        present.unobserve(target);
        target.dataset.productVisible='true';
        const svg=target.querySelector('[data-product]');
        if(svg)playObject(svg,keys.get(target));
      }
    },{threshold:.28});
    document.querySelectorAll('.chapter-cover,.object-stage,.prep-layout>div:first-child').forEach(host=>{
      if(host.querySelector('.oi-native-art,.oi-motion-wrap'))return;
      const key=host.closest('[data-workflow]')?.dataset.workflow||document.body.dataset.profile||'hr';
      keys.set(host,key);
      prepare.observe(host);present.observe(host);
      host.addEventListener('pointerenter',e=>{
        if(e.pointerType!=='mouse'||!fine.matches)return;
        const svg=host.querySelector('[data-product]');
        if(svg)playObject(svg,key);
      });
    });
    const rail=document.getElementById('workflowControl');
    if(rail?.querySelector('.service-icon:not(.oi-micro)')){
      const miniature=new IntersectionObserver(entries=>{
        if(!entries.some(entry=>entry.isIntersecting))return;
        miniature.disconnect();
        const img=new Image();
        img.src=plates.tabs;
        img.decode().then(()=>{
          rail.querySelectorAll('[data-pick-workflow]').forEach(button=>{
            const pos=Object.keys(counts).indexOf(button.dataset.pickWorkflow);
            if(pos>=0)button.querySelector('.service-icon:not(.oi-micro)')?.replaceChildren(tile(img.src,5,pos));
          });
        }).catch(()=>{});
      },{rootMargin:'150px'});
      miniature.observe(rail);
    }
  }
  function reveal(target){
    // Chapter artwork enters with a legible, finite camera-like move, not a text fade.
    if(target.matches('.oi-route-figure,.oi-finance-documents,.delivery-art.oi-finance-native,.finance-orbit-art.oi-finance-native')){
      // Distinct camera choreography for each native illustration; the still
      // is never hidden. Perspective stays on the artwork, never on text.
      const doc=target.matches('.oi-finance-documents'),result=target.matches('.delivery-art'),route=target.matches('.oi-route-figure');
      const art=route?target.querySelector('img'):target;
      const start=doc?'perspective(900px) translate3d(-12px,22px,0) rotateY(-12deg) rotateX(7deg) scale(.91)':result?'perspective(900px) translate3d(0,28px,0) rotateX(13deg) rotateY(8deg) scale(.88)':route?'perspective(900px) translate3d(0,12px,0) rotateX(8deg) scale(.94)':'perspective(900px) translate3d(10px,16px,0) rotateY(10deg) scale(.92)';
      animate(art,[{transform:start,opacity:1},{transform:'perspective(900px) translate3d(0,-3px,0) scale(1.015)',opacity:1,offset:.76},{transform:'none',opacity:1}],{duration:doc?1250:result?1450:1100});
      return;
    }
    // Touch scroll competes with SVG-group paint. Move each decorative illustration
    // as one surface instead of animating every leaf. Never move interactive text.
    if(!fine.matches&&narrow.matches&&target.matches('.case-art,.prop,.delivery-art,.format-art svg,.phase,.emblem,.finance-orbit-art')){
      animate(target,[{translate:'0 18px',scale:'.95',opacity:.85},{translate:'0 -2px',scale:'1.01',opacity:1,offset:.72},{translate:'0 0',scale:'1',opacity:1}],{duration:760});
      return;
    }
    for(const host of target.querySelectorAll('[data-studio="seal"],[data-studio="approval"]')){
      host.dataset.revealed='true';
      const strip=host.querySelector('.turn-strip');
      if(strip)spin(strip);
    }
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
    }else if(target.matches('.oi-finance-native,.oi-finance-documents')){
      animate(target,[{translate:'0 16px',rotate:'-2deg',scale:'.96',opacity:.86},
        {translate:'0 -3px',rotate:'.4deg',scale:'1.01',opacity:1,offset:.72},
        {translate:'0 0',rotate:'0deg',scale:'1',opacity:1}],{duration:900,easing:EASE});
    }else if(target.matches('.studio-calendar,.finance-orbit-art')){
      // Animate inner groups so the authored parent rotation is preserved.
      const pieces=target.querySelectorAll('.studio-piece,.finance-piece');
      pieces.forEach((el,i)=>animate(el,[{translate:(i===0?'-7px':'12px')+' '+(12+i*4)+'px',scale:'.94',opacity:.68},{translate:'0 0',scale:'1',opacity:1}],{duration:720+i*55,delay:i*100,fill:'backwards'}));
    }else if(target.matches('.phase')){
      target.querySelectorAll('.part').forEach((el,i)=>animate(el,[
        {translate:(i%2?'14px':'-12px')+' '+(18-i*3)+'px',opacity:.45},
        {translate:'0 0',opacity:1}
      ],{duration:640,delay:i*95,fill:'backwards'}));
    }else if(target.matches('.delivery-art')){
      target.querySelectorAll('.leaf').forEach((el,i)=>animate(el,[
        {translate:(i===0?'-20px':i===1?'20px':'0')+' '+(i===3?'-16px':'24px'),opacity:.5},
        {translate:'0 0',opacity:1}
      ],{duration:700,delay:i*68,fill:'backwards'}));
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
    document.querySelectorAll('.chapter-cover,.scheme,.case-art,.phase,.prop,.service-object,.emblem,.delivery-art,.format-art svg,.finance-orbit-art,.oi-finance-documents,.oi-route-figure').forEach(el=>observer.observe(el));
  }
  // Explicit service navigation: one responsive acknowledgment, no scroll hijacking.
  document.getElementById('workGuide')?.addEventListener('workflowchange',event=>{
    const button=event.detail?.button;
    if(button&&inView(button))animate(button.querySelector('.service-icon'),[
      {scale:'.94',opacity:.86},{scale:'1',opacity:1}],{duration:280,easing:EASE});
  });
  // New authored artworks use the same one-shot reveal and cancellation policy.
  const financialBoard=document.getElementById('clarityBoard');
  // A finite optical reading cursor follows the *actual* selected cash-flow path.
  // No invented coordinates or parallel financial state; only the marker is animated.
  let cashReading=null;
  function stopCashflow(){if(!cashReading)return;cancelAnimationFrame(cashReading.id);cashReading.marker.remove();cashReading=null}
  function scanCashflow(panel){
    stopCashflow();
    const chart=panel?.querySelector('.clarity-chart'),path=chart?.querySelector('.clarity-line');
    if(!path||!inView(chart)||!allowed())return;
    let marker=chart.querySelector('.oi-cash-cursor');
    if(!marker){
      const ns='http://www.w3.org/2000/svg';
      marker=document.createElementNS(ns,'g');
      marker.setAttribute('class','oi-cash-cursor');marker.setAttribute('aria-hidden','true');
      for(const [cls,r] of [['oi-cash-halo','12'],['oi-cash-core','4.5']]){
        const circle=document.createElementNS(ns,'circle');circle.setAttribute('r',r);circle.setAttribute('class',cls);marker.append(circle);
      }
      chart.append(marker);
    }
    const length=path.getTotalLength();if(!length)return;
    // SVG presentation transforms avoid the WebKit stalled WAAPI compositor.
    // Preserve 33 authored path samples, linear timing, and finite cleanup.
    const samples=Array.from({length:33},(_,i)=>path.getPointAtLength(length*i/32));
    marker.dataset.samples=String(samples.length);
    marker.dataset.first=JSON.stringify([samples[0].x,samples[0].y]);
    marker.dataset.last=JSON.stringify([samples[32].x,samples[32].y]);
    const reading={marker,id:0,start:null};cashReading=reading;
    function frame(now){
      if(cashReading!==reading)return;
      if(!allowed()||panel.hidden||!inView(chart)){stopCashflow();return}
      if(reading.start===null)reading.start=now;
      const t=Math.min(1,(now-reading.start)/1450);
      if(t>=1){stopCashflow();return}
      const u=t*32,i=Math.min(31,Math.floor(u)),f=u-i,a=samples[i],b=samples[i+1];
      marker.setAttribute('transform','translate('+(a.x+(b.x-a.x)*f)+' '+(a.y+(b.y-a.y)*f)+')');
      marker.style.opacity=String(Math.min(1,t*12,(1-t)*12));
      marker.dataset.progress=t.toFixed(5);
      reading.id=requestAnimationFrame(frame);
    }
    reading.id=requestAnimationFrame(frame);
  }
  // Observe the actual chart, not its much taller parent. On mobile the
  // board can intersect long before the chart itself enters the viewport.
  let readPanel=null,chartObserver=null;
  if(financialBoard&&'IntersectionObserver' in window){
    chartObserver=new IntersectionObserver(entries=>{
      for(const entry of entries){
        const panel=entry.target.closest('[data-clarity-panel]');
        if(!panel||panel.hidden)continue;
        if(!entry.isIntersecting){if(readPanel===panel)readPanel=null;if(cashReading?.marker.closest('[data-clarity-panel]')===panel)stopCashflow();continue}
        if(readPanel===panel||!allowed())continue;
        readPanel=panel;scanCashflow(panel);
      }
    },{threshold:[0,.12]});
    financialBoard.querySelectorAll('.clarity-chart').forEach(chart=>chartObserver.observe(chart));
  }
  financialBoard?.addEventListener('claritychange',()=>{
    const panel=financialBoard.querySelector('[data-clarity-panel]:not([hidden])');
    stopCashflow();cancelWithin(financialBoard);
    if(!panel||!allowed())return;
    // The full chart and totals are static authored artwork. Animate their
    // composited HTML/SVG surfaces, not stroke-dashoffset (which repaints the
    // path on each WebKit frame). All values stay readable while settling.
    animate(panel.querySelector('.clarity-chart'),[{opacity:.86},{opacity:1}],{duration:260,easing:EASE});
    animate(panel.querySelector('.clarity-totals'),[{opacity:.91,transform:'translateY(3px)'},{opacity:1,transform:'translateY(0px)'}],{duration:220,easing:EASE});
    if(inView(panel.querySelector('.clarity-chart'))){readPanel=panel;scanCashflow(panel)}else readPanel=null;
    const art=document.querySelector('.finance-orbit-art');
    if(inView(art))animate(art,[{translate:'0 0',rotate:'0deg',scale:'1'},
      {translate:'0 -9px',rotate:'-1.6deg',scale:'1.035',offset:.43},
      {translate:'0 0',rotate:'0deg',scale:'1'}],{duration:840,easing:EASE});
  });
  // One route owner: native anchors and reading position; no scroll interception.
  const process=document.getElementById('advantages');
  const routeLinks=[...document.querySelectorAll('.oi-route-nav a')];
  const routeStages=routeLinks.map(a=>document.getElementById(a.hash.slice(1)));
  const routeFigure=process?.querySelector('.oi-route-figure');
  let routeFrame=0,routeVisible=false,routeIndex=-1,requestedRoute=-1,routeDeadline=0,arrivedAt=null;
  function setRouteIndex(next){
    if(next<0||next>=routeLinks.length||next===routeIndex)return;
    routeLinks[routeIndex]?.removeAttribute('aria-current');
    routeStages[routeIndex]?.removeAttribute('data-oi-current');
    routeLinks[next].setAttribute('aria-current','step');
    routeStages[next]?.setAttribute('data-oi-current','');routeIndex=next;
    if(routeFigure){routeFigure.dataset.routeStep=String(next);if(inView(routeFigure))animate(routeFigure.querySelector('.oi-route-beacon'),[{scale:'.72',opacity:.65},{scale:'1.16',opacity:1,offset:.65},{scale:'1',opacity:1}],{duration:420})}
  }
  function clearRouteRequest(){requestedRoute=-1;arrivedAt=null;clearTimeout(routeDeadline);routeDeadline=0}
  function requestRoute(next){
    if(next<0||next>=routeLinks.length)return;
    clearRouteRequest();requestedRoute=next;setRouteIndex(next);
    // Keep an explicit anchor selection stable while native smooth scrolling
    // passes other stages. Release when the destination actually arrives.
    routeDeadline=setTimeout(()=>{clearRouteRequest();scheduleRoute()},2000);
    scheduleRoute();
  }
  function syncRouteFragment(){
    const next=routeLinks.findIndex(a=>a.hash===location.hash);
    if(next>=0)requestRoute(next);else clearRouteRequest();
    scheduleRoute();
  }
  function drawRoute(){
    routeFrame=0;
    if(document.hidden||!routeVisible||routeStages.length!==5||routeStages.some(e=>!e))return;
    // Native fragment alignment includes both root scroll padding and target margin.
    const padding=parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)||0;
    const lineFor=stage=>padding+(parseFloat(getComputedStyle(stage).scrollMarginTop)||0);
    if(requestedRoute>=0){
      const target=routeStages[requestedRoute];
      if(arrivedAt!==null){
        if(Math.abs(scrollY-arrivedAt)<=16){setRouteIndex(requestedRoute);return}
        clearRouteRequest();
      }else{
        if(Math.abs(target.getBoundingClientRect().top-lineFor(target))<=8){
          arrivedAt=scrollY;clearTimeout(routeDeadline);routeDeadline=0;
        }
        setRouteIndex(requestedRoute);return;
      }
    }
    let next=0;
    routeStages.forEach((stage,i)=>{if(stage.getBoundingClientRect().top<=lineFor(stage)+8)next=i});
    setRouteIndex(next);
  }
  function scheduleRoute(){if(!routeFrame&&routeVisible&&!document.hidden)routeFrame=requestAnimationFrame(drawRoute)}
  function resetRoute(){if(routeFrame)cancelAnimationFrame(routeFrame);routeFrame=0}
  if(process&&routeLinks.length===5&&routeStages.every(Boolean)){
    if('IntersectionObserver' in window)new IntersectionObserver(([entry])=>{
      routeVisible=entry.isIntersecting;
      if(routeVisible)scheduleRoute();else resetRoute();
    }).observe(process);
    else{routeVisible=true;scheduleRoute()}
    window.addEventListener('scroll',scheduleRoute,{passive:true});
    window.addEventListener('resize',scheduleRoute,{passive:true});
    // Native fragment selection must work before the asynchronous intersection callback,
    // including restored deep links and reduced-motion navigation.
    routeLinks.forEach((a,i)=>a.addEventListener('click',event=>{
      if(event.defaultPrevented||event.button!==0||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
      requestRoute(i);
    }));
    const interruptRoute=()=>{if(requestedRoute>=0){clearRouteRequest();scheduleRoute()}};
    for(const type of ['wheel','touchstart'])window.addEventListener(type,interruptRoute,{passive:true});
    window.addEventListener('keydown',event=>{
      if(['PageUp','PageDown','Home','End','ArrowUp','ArrowDown',' '].includes(event.key))interruptRoute();
    });
    window.addEventListener('hashchange',syncRouteFragment);
    window.addEventListener('pageshow',syncRouteFragment);
    syncRouteFragment();
    window.addEventListener('pagehide',()=>{clearRouteRequest();resetRoute();stopCashflow()});
  }
  // Report state changes are interruptible; no second timeline owns the rows.
  const report=document.getElementById('report');
  let reportTargets=[];
  // Assemble the three real source records on arrival; the actual report
  // action and arithmetic remain controlled by the original button.
  if(report&&'IntersectionObserver' in window){
    const source=report.querySelector('.papers');
    if(source)new IntersectionObserver((entries,observer)=>{
      if(!entries.some(e=>e.isIntersecting)||!allowed()||report.classList.contains('sorted'))return;
      observer.disconnect();
      reportTargets=[...source.querySelectorAll('.loose')];
      reportTargets.forEach((row,i)=>animate(row,[{translate:(i===0?'-18px':i===1?'17px':'0px')+' '+(16+i*7)+'px',rotate:(i===0?'-2deg':i===1?'1.8deg':'0deg'),scale:'.94',opacity:.84},{translate:'0 0',rotate:'0deg',scale:'1',opacity:1}],{duration:920,delay:i*105,fill:'backwards'}));
    },{threshold:.25}).observe(source);
  }
  report?.addEventListener('reportchange',()=>{
    cancelTargets(reportTargets);reportTargets=[];
    const sorted=report.classList.contains('sorted');
    const incoming=report.querySelectorAll(sorted?'.summary-print .balance':'.papers .loose');
    reportTargets=[...incoming];
    incoming.forEach((row,i)=>animate(row,[
      {translate:(sorted?(i%2?'16px':'-16px'):'0px')+' '+(sorted?18:8)+'px',rotate:sorted?(i%2?'1deg':'-1deg'):'0deg',scale:'.975',opacity:.78},
      {translate:'0 0',rotate:'0deg',scale:'1',opacity:1}
    ],{duration:sorted?620:360,delay:i*85,fill:'backwards'}));
    const documentArt=document.querySelector('.oi-finance-documents');
    if(inView(documentArt))animate(documentArt,[{scale:'1',translate:'0 0',rotate:'0deg'},
      {scale:'1.045',translate:'0 -6px',rotate:sorted?'1.5deg':'-1.5deg',offset:.42},
      {scale:'1',translate:'0 0',rotate:'0deg'}],{duration:880});
    if(sorted){
      const total=report.querySelector('.total b');
      if(total)reportTargets.push(total);
      animate(total,[{opacity:.82,scale:'.96'},{opacity:1,scale:'1'}],{duration:360,delay:110});
    }
  });
  report?.addEventListener('reportinspect',event=>{
    cancelTargets(reportTargets);reportTargets=[];
    const row=report.querySelector('.papers .'+event.detail.key);
    if(row){
      reportTargets=[row];
      animate(row,[{translate:'0 4px',scale:'.985'},{translate:'0 0',scale:'1'}],{duration:300,easing:EASE});
    }
  });
  const analysisLens=document.getElementById('analysisLens');
  analysisLens?.addEventListener('toggle',()=>{
    const optic=analysisLens.querySelector('.oi-analysis-optic img');
    if(!analysisLens.open){cancelWithin(analysisLens);return}
    if(inView(optic))animate(optic,[{rotate:'-14deg',scale:'.88',opacity:.82},
      {rotate:'3deg',scale:'1.025',opacity:1,offset:.72},
      {rotate:'0deg',scale:'1',opacity:1}],{duration:820,easing:EASE});
  });
  const quiz=document.getElementById('quiz');
  const options=quiz?.querySelector('.options');
  const result=document.getElementById('chooserResult');
  if(quiz&&options&&'MutationObserver' in window){
    let quizTargets=[];
    const observer=new MutationObserver(()=>{
      cancelTargets(quizTargets);quizTargets=[];
      if(quiz.hidden||!allowed())return;
      const bounds=quiz.getBoundingClientRect();
      if(bounds.bottom<0||bounds.top>innerHeight)return;
      const direction=quiz.dataset.direction==='back'?-1:1;
      const title=quiz.querySelector('#promptTitle');
      quizTargets=[title,...options.children].filter(Boolean);
      animate(title,[{translate:(direction*6)+'px 0',opacity:.9},{translate:'0 0',opacity:1}],{duration:TIME.step});
      Array.from(options.children).forEach((el,i)=>animate(el,[{translate:(direction*6)+'px 0',opacity:.88},{translate:'0 0',opacity:1}],{duration:TIME.step,delay:Math.min(i,4)*18,fill:'backwards'}));
    });
    observer.observe(options,{childList:true});
    if(result)new MutationObserver(()=>{
      cancelTargets(quizTargets);quizTargets=[];
      cancelWithin(result);
      if(!result.hidden&&inView(result))lift(result,6,TIME.arrival);
    }).observe(result,{attributes:true,attributeFilter:['hidden']});
  }
  for(const details of document.querySelectorAll('.faq-card details,.checklists details,.service-faq details,.work-contents,.service-draft')){
    details.addEventListener('toggle',()=>{
      cancelWithin(details);
      if(!details.open||!inView(details))return;
      Array.from(details.children).filter(el=>el.tagName!=='SUMMARY').forEach(el=>animate(el,[
        {translate:'0 -3px',opacity:.9},{translate:'0 0',opacity:1}],{duration:TIME.step}));
    });
  }
  // Copy success is emitted only after the actual clipboard write succeeds.
  document.addEventListener('copyconfirmed',event=>{
    const button=event.target;
    if(!button?.matches?.('[data-copy],[data-copy-service]')||!inView(button))return;
    animate(button.querySelector('svg')||button.querySelector('span')||button,[
      {scale:'.96',opacity:.9},{scale:'1',opacity:1}],{duration:TIME.acknowledge});
  });
  // Cancel scene animations and pending staggers when outside the viewport.
  if('IntersectionObserver' in window){
    const scenes=new IntersectionObserver(entries=>{
      for(const entry of entries)if(!entry.isIntersecting){if(entry.target.classList.contains('hero-copy'))stopHero?.();cancelWithin(entry.target)}
    });
    document.querySelectorAll('.hero-copy,.chapter-cover,.scheme,.case-art,.phase,.prop,.service-object,.emblem,.delivery-art,.format-art,.finance-object,.oi-finance-documents,.oi-route-figure,#report,#quiz,#clarityBoard').forEach(el=>scenes.observe(el));
  }
  const motionPreference=()=>{
    if(!allowed())stopMotion();
    if(document.hidden)resetRoute();else scheduleRoute();
  };
  reduce.addEventListener?.('change',motionPreference);
  forced.addEventListener?.('change',motionPreference);
  document.addEventListener('visibilitychange',motionPreference);
  new MutationObserver(motionPreference).observe(root,{attributes:true,attributeFilter:['class']});
  window.addEventListener('pageshow',motionPreference);
  // Rounded-rectangle rim normals. Only the edge displaces the background;
  // the center remains neutral. No per-frame map generation.
  function lensNormal(x,y,w,h,r,band){
    const cx=w/2,cy=h/2;
    const dx=x-cx,dy=y-cy;
    const qx=Math.abs(dx)-(cx-r),qy=Math.abs(dy)-(cy-r);
    const ox=Math.max(qx,0),oy=Math.max(qy,0);
    const distance=Math.hypot(ox,oy)+Math.min(Math.max(qx,qy),0)-r;
    const depth=-distance;
    if(depth<0||depth>=band)return [128,128];
    let nx=0,ny=0;
    const len=Math.hypot(ox,oy);
    if(len>0){nx=Math.sign(dx)*ox/len;ny=Math.sign(dy)*oy/len}
    else if(qx>qy)nx=Math.sign(dx);
    else ny=Math.sign(dy);
    const t=depth/band;
    const amplitude=76*Math.sin(Math.PI*t)**2;
    return [128-nx*amplitude,128-ny*amplitude];
  }
  const bar=document.querySelector('.topbar');
  const transparent=matchMedia('(prefers-reduced-transparency: reduce)');
  const hasOptics=bar&&/Chrome\//.test(navigator.userAgent)&&
    'ResizeObserver' in window&&window.CSS?.supports('backdrop-filter','blur(16px) url(#glass-edge)');
  if(hasOptics){
    const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
    svg.setAttribute('aria-hidden','true');
    svg.setAttribute('width','0');svg.setAttribute('height','0');
    svg.style.position='absolute';
    svg.innerHTML='<filter id="glass-edge" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feImage result="lens" preserveAspectRatio="none"/><feDisplacementMap in="SourceGraphic" in2="lens" scale="10" xChannelSelector="R" yChannelSelector="G"/></filter>';
    document.body.append(svg);
    const map=svg.querySelector('feImage');
    const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d');
    let cached='',timer=0;
    const eligible=()=>allowed()&&fine.matches&&!narrow.matches&&!transparent.matches&&!forced.matches;
    function shape(){
      if(!eligible()||!ctx){delete root.dataset.optics;return}
      const bounds=bar.getBoundingClientRect();
      if(bounds.width<2||bounds.height<2){delete root.dataset.optics;return}
      const scale=Math.min(.5,640/bounds.width,64/bounds.height);
      const w=Math.max(1,Math.round(bounds.width*scale)),h=Math.max(1,Math.round(bounds.height*scale));
      const radius=parseFloat(getComputedStyle(bar).borderTopLeftRadius)||16;
      const r=Math.min(w/2,h/2,radius*scale);
      const key=[w,h,r.toFixed(2)].join(':');
      if(cached===key){root.dataset.optics='edge';return}
      try{
        canvas.width=w;canvas.height=h;
        const pixels=ctx.createImageData(w,h),band=Math.max(1,9*scale);
        for(let y=0;y<h;y++)for(let x=0;x<w;x++){
          const [red,green]=lensNormal(x+.5,y+.5,w,h,r,band);
          const i=4*(y*w+x);pixels.data[i]=red;pixels.data[i+1]=green;
          pixels.data[i+2]=128;pixels.data[i+3]=255;
        }
        ctx.putImageData(pixels,0,0);
        const data=canvas.toDataURL('image/png');
        if(!data.startsWith('data:image/png'))throw Error('Optics map unavailable');
        map.setAttribute('href',data);
        cached=key;root.dataset.optics='edge';
      }catch{cached='';delete root.dataset.optics}
    }
    function queueShape(){
      clearTimeout(timer);
      if(!eligible()){delete root.dataset.optics;return}
      timer=setTimeout(shape,140);
    }
    new ResizeObserver(queueShape).observe(bar);
    for(const pref of [reduce,fine,narrow,transparent,forced])pref.addEventListener?.('change',queueShape);
    new MutationObserver(queueShape).observe(root,{attributes:true,attributeFilter:['class']});
    document.addEventListener('visibilitychange',queueShape);
    window.addEventListener('pageshow',queueShape);
    queueShape();
  }
})();

// OI command press lifecycle: one delegated owner, no pointer capture or input delay.
(() => {
  const selector='.btn,.icon-btn,.share-service,.anatomy-options button,.workflow-tabs button,.clarity-options button';
  let active=null, pointer=null;
  function clear(){
    active?.removeAttribute('data-oi-pressed');
    active=null;pointer=null;
  }
  document.addEventListener('pointerdown',event=>{
    if(!event.isPrimary || event.button!==0) return;
    const target=event.target instanceof Element ? event.target.closest(selector) : null;
    clear();
    if(!target || target.matches(':disabled,[aria-disabled="true"]')) return;
    active=target;pointer=event.pointerId;active.setAttribute('data-oi-pressed','');
  },{capture:true,passive:true});
  for(const name of ['pointerup','pointercancel','lostpointercapture']){
    window.addEventListener(name,event=>{if(event.pointerId===pointer)clear()},{capture:true,passive:true});
  }
  window.addEventListener('blur',clear);
  window.addEventListener('pagehide',clear);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)clear()});
})();
