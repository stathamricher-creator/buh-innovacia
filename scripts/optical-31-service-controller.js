// Optical 3.1 — one visible cinematic scene, one owner, deterministic cleanup.
// The original still is always present; four native H264 scenes use browser decoding.
(()=>{
 const wrap=document.querySelector('[data-oi-service-motion]');
 if(!wrap)return;
 const stage=wrap.closest('.object-stage'),picture=wrap.querySelector('picture'),poster=picture.querySelector('img');
 const replay=stage.querySelector('[data-service-replay]'),template=wrap.querySelector('template');
 const root=document.documentElement,reduce=matchMedia('(prefers-reduced-motion: reduce)'),forced=matchMedia('(forced-colors: active)'),mobile=matchMedia('(max-width:480px)');
 let visible=false,ready=false,attempted=false,active=null,settled=null,token=0,timer=0,frameId=0,theme=root.dataset.theme,band=mobile.matches;
 const still=()=>reduce.matches||forced.matches||root.classList.contains('economy')||navigator.connection?.saveData===true;
 const allowed=()=>ready&&visible&&!document.hidden&&!still();
 function label(state){
  if(wrap.dataset.cinemaState!==state)wrap.dataset.cinemaState=state;
  const hide=still()||!ready;
  if(replay.hidden!==hide)replay.hidden=hide;
  const running=state==='loading'||state==='playing';
  const accessible=running?'Остановить сцену':'Воспроизвести сцену';
  const caption=running?'Остановить':'Повторить сцену',span=replay.querySelector('span');
  if(replay.getAttribute('aria-label')!==accessible)replay.setAttribute('aria-label',accessible);
  if(span.textContent!==caption)span.textContent=caption;
  if(replay.classList.contains('is-playing')!==running)replay.classList.toggle('is-playing',running);
 }
 function release(settle=false,state='poster'){
  ++token;clearTimeout(timer);
  if(active){
   if(active instanceof HTMLVideoElement){
    if(frameId&&active.cancelVideoFrameCallback)active.cancelVideoFrameCallback(frameId);
    frameId=0;active.pause();active.removeAttribute('src');active.load();
   }else active.removeAttribute('src');
   active.remove();active=null;
  }
  if(!settle||!settled?.complete||!settled.naturalWidth){settled?.remove();settled=null}
  label(settled?'settled':state);
 }
 function play(){
  if(!allowed()||active)return;
  attempted=true;release();delete wrap.dataset.presentedTime;const id=++token;
  if(template){
   const film=template.content.querySelector('video').cloneNode(true);
   const dark=root.dataset.theme==='dark';
   const src=mobile.matches?(dark?film.dataset.mobileDarkMp4:film.dataset.mobileMp4):(dark?film.dataset.darkMp4:film.dataset.mp4);
   if(!src||!film.canPlayType('video/mp4')){label('unsupported');return}
   film.muted=true;film.defaultMuted=true;film.playsInline=true;film.preload='auto';
   active=film;
   settled=new Image();settled.className='oi-motion-art oi-cinema-still';settled.alt='';settled.width=settled.height=896;settled.decoding='async';
   wrap.append(settled,film);settled.src=film.dataset.motionPoster;
   label('loading');
   let lastPresented=-1,completionQueued=false;
   const complete=()=>{
    if(id!==token||active!==film||completionQueued)return;
    completionQueued=true;
    // Do not turn a stalled film into a successful completion. Only a genuine
    // ended event or a presented final frame at the decoded duration qualifies.
    requestAnimationFrame(()=>requestAnimationFrame(()=>{if(id===token&&active===film)release(true,'settled')}));
   };
   const onFrame=(_now,meta)=>{
    if(id!==token||active!==film||!allowed())return;
    if(wrap.dataset.cinemaState!=='playing')label('playing');
    lastPresented=meta.mediaTime;
    wrap.dataset.presentedTime=String(lastPresented);
    if(Number.isFinite(film.duration)&&lastPresented>=film.duration-1/24-.004&&film.currentTime>=film.duration-.05){complete();return}
    frameId=film.requestVideoFrameCallback(onFrame);
   };
   const reveal=()=>{if(id===token&&active===film&&allowed())label('playing')};
   film.addEventListener('playing',()=>{
    if(id!==token||!allowed())return;
    if(film.requestVideoFrameCallback)frameId=film.requestVideoFrameCallback(onFrame);else requestAnimationFrame(()=>requestAnimationFrame(reveal));
   },{once:true});
   film.addEventListener('ended',complete,{once:true});
   film.addEventListener('timeupdate',()=>{if(Number.isFinite(film.duration)&&film.currentTime>=film.duration-.01&&lastPresented>=film.duration-1/24-.004)complete()});
   film.addEventListener('error',()=>{if(id===token)release(false,'error')},{once:true});
   film.src=src;film.play().catch(()=>{if(id===token)release(false,'error')});
   timer=setTimeout(()=>{if(id===token)release(false,'timeout')},12000);
  }else{
   const px=poster.getBoundingClientRect().width*Math.max(1,devicePixelRatio),tier=px<=384?384:px<=640?640:896;
   const src=picture.dataset['motion'+tier];if(!src){label('unsupported');return}
   const img=new Image();img.className='oi-motion-art oi-cinema-frame';img.alt='';img.width=img.height=tier;img.decoding='async';
   active=img;wrap.append(img);label('loading');
   img.addEventListener('load',()=>{
    if(id!==token)return;if(!allowed()){release();return}
    clearTimeout(timer);label('playing');
    timer=setTimeout(()=>{if(id===token)release(false,'settled')},1600);
   },{once:true});
   img.addEventListener('error',()=>{if(id===token)release(false,'error')},{once:true});
   img.src=src;timer=setTimeout(()=>{if(id===token)release(false,'timeout')},12000);
  }
 }
 function sync(){
  if(!allowed()){if(active||settled||still())release();return}
  if(replay.hidden)replay.hidden=false;
  if(!attempted)play();
 }
 replay.addEventListener('click',()=>{if(active)release();else if(allowed())play()});
 const unlock=async()=>{
  try{await poster.decode()}catch{return}
  requestAnimationFrame(()=>requestAnimationFrame(()=>{ready=true;label('poster');sync()}));
 };
 if(document.readyState==='complete')unlock();else window.addEventListener('load',unlock,{once:true});
 if('IntersectionObserver' in window)new IntersectionObserver(([e])=>{visible=e.isIntersecting&&e.intersectionRatio>=.25;sync()},{threshold:.25}).observe(wrap);
 else visible=true;
 for(const q of [reduce,forced])q.addEventListener('change',sync);
 navigator.connection?.addEventListener?.('change',sync);
 document.addEventListener('visibilitychange',sync);
 new MutationObserver(()=>{
  const next=root.dataset.theme;
  // A single authenticated RGBA final still is used by both film themes.
  // Keep the decoded transparent still when the background changes.
  // An active baked-background film must still be released immediately.
  if(next!==theme){theme=next;if(active)release()}
  sync();
 }).observe(root,{attributes:true,attributeFilter:['class','data-theme']});
 mobile.addEventListener('change',()=>{if(band!==mobile.matches){band=mobile.matches;if(active||settled)release()}sync()});
 window.addEventListener('pagehide',()=>release());window.addEventListener('pageshow',sync);
 label('poster');
})();
