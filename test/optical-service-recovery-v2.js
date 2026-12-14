// Experimental direct native video, no Canvas, texture upload or JS frame compositor.
(()=>{
 const p=document.querySelector('[data-oi-direct]');if(!p)return;
 const poster=p.querySelector('img'),wrap=p.parentElement,reduce=matchMedia('(prefers-reduced-motion: reduce)');
 const root=document.documentElement;let ready=false,visible=false,started=false,video=null,token=0,callback=0,deadline=0,count=0,last=-1,trace=[];
 const allowed=()=>ready&&visible&&!reduce.matches&&!document.hidden&&!root.classList.contains('economy')&&navigator.connection?.saveData!==true;
 p.dataset.motionState='poster';
 function stop(state='poster'){
  ++token;clearTimeout(deadline);
  if(video){if(callback&&video.cancelVideoFrameCallback)video.cancelVideoFrameCallback(callback);video.pause();video.removeAttribute('src');video.load();video.remove();video=null}
  p.dataset.motionState=state;
 }
 function sync(){
  if(!allowed()){if(video)stop();return}
  if(started||!poster.complete||!poster.naturalWidth)return;started=true;
  const id=++token;video=document.createElement('video');video.className='oi-motion-art oi-direct-video';video.width=video.height=896;
  video.muted=true;video.defaultMuted=true;video.playsInline=true;video.preload='auto';video.tabIndex=-1;video.setAttribute('aria-hidden','true');
  if(!video.canPlayType('video/mp4')||!video.requestVideoFrameCallback){stop('unsupported');return}
  function frame(now,m){
   if(id!==token||!video)return;
   if(m.mediaTime!==last){last=m.mediaTime;count++;trace.push({mediaTime:m.mediaTime,presented:m.presentedFrames,at:now});p.dataset.frames=String(count)}
   callback=video.requestVideoFrameCallback(frame);
  }
  video.addEventListener('playing',()=>{if(id===token)p.dataset.motionState='playing'},{once:true});
  video.addEventListener('ended',()=>{if(id===token){p.dataset.trace=JSON.stringify(trace);stop('complete')}},{once:true});
  video.addEventListener('error',()=>{if(id===token)stop('error')},{once:true});
  wrap.append(video);p.dataset.motionState='loading';deadline=setTimeout(()=>{if(id===token)stop('timeout')},12000);
  video.src=p.dataset.oiDirect;callback=video.requestVideoFrameCallback(frame);video.play().catch(()=>{if(id===token)stop('error')});
 }
 const release=async()=>{try{await poster.decode()}catch{return}requestAnimationFrame(()=>requestAnimationFrame(()=>{ready=true;sync()}))};
 if(document.readyState==='complete')release();else window.addEventListener('load',release,{once:true});
 const obs=new IntersectionObserver(([e])=>{visible=e.isIntersecting&&e.intersectionRatio>=.25;sync()},{threshold:.25});obs.observe(wrap);
 reduce.addEventListener('change',sync);document.addEventListener('visibilitychange',sync);
 window.addEventListener('resize',()=>{if(video)stop()});window.addEventListener('pagehide',()=>{stop();obs.disconnect()});
 // Unrelated root classes (layout priming and feedback) must not cancel playback.
 let previousTheme=root.dataset.theme,previousEconomy=root.classList.contains('economy');
 new MutationObserver(()=>{
  const nextTheme=root.dataset.theme,nextEconomy=root.classList.contains('economy');
  const changed=nextTheme!==previousTheme||nextEconomy!==previousEconomy;
  previousTheme=nextTheme;previousEconomy=nextEconomy;
  if(!changed)return;
  if(video)stop();
  sync();
 }).observe(root,{attributes:true,attributeFilter:['class','data-theme']});
})();
