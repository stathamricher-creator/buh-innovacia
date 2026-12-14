// Candidate one-shot native service motion. The authored poster always exists.
// No polling animation loop, no global state, no loading offscreen or reduced-motion.
(()=>{
  const picture=document.querySelector('.object-stage picture.oi-native-art');
  if(!picture)return;
  const poster=picture.querySelector('img');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let visible=false,started=false,token=0,active=null,observer=null,stopTimer=0;
  const allowed=()=>visible&&!document.hidden&&!reduced.matches&&!document.documentElement.classList.contains('economy')&&navigator.connection?.saveData!==true;
  function stop(){
    ++token;clearTimeout(stopTimer);
    if(active){active.remove();active.removeAttribute('src');active=null}
    if(picture.dataset.motionState!=='idle')picture.dataset.motionState='poster';
  }
  function update(){
    if(!allowed()){stop();return}
    if(started||!poster.complete||!poster.naturalWidth)return;
    const px=poster.getBoundingClientRect().width*Math.max(1,devicePixelRatio);
    const tier=px<=384?384:px<=640?640:896;
    const src=picture.dataset['motion'+tier];
    if(!src)return;
    started=true;const id=++token;
    const img=new Image();
    img.className='oi-motion-art oi-motion-image';img.alt='';img.width=tier;img.height=tier;
    img.decoding='async';active=img;picture.dataset.motionState='loading';
    img.addEventListener('load',()=>{
      if(id!==token||!allowed()){img.removeAttribute('src');return}
      picture.dataset.motionState='playing';
      picture.dataset.motionTier=String(tier);
      stopTimer=setTimeout(()=>{if(id===token&&active===img){picture.dataset.motionState='settled'}},1600);
    },{once:true});
    img.addEventListener('error',()=>{if(id===token)stop()},{once:true});
    // Connect to its permanent DOM position before assigning src. Never move a
    // loaded image into a picture, which triggers source selection and another request.
    picture.after(img);img.src=src;
  }
  picture.dataset.motionState='idle';
  poster.addEventListener('load',update);
  if('IntersectionObserver' in window){
    observer=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting&&entry.intersectionRatio>=.25;update()},{threshold:.25});
    observer.observe(picture.parentElement);
  }
  reduced.addEventListener('change',update);
  navigator.connection?.addEventListener?.('change',update);
  document.addEventListener('visibilitychange',update);
  new MutationObserver(update).observe(document.documentElement,{attributes:true,attributeFilter:['class']});
  window.addEventListener('pagehide',stop);
  window.addEventListener('pageshow',update);
})();