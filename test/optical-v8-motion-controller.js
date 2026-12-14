// Candidate V8: a single native motion owner. Authored poster is always available.
(()=>{
 const scene=document.querySelector('[data-oi-native-hero]');
 if(!scene)return;
 const stage=scene.querySelector('.oi-native-hero'),poster=stage.querySelector('img'),button=scene.querySelector('#replay');
 const reduce=matchMedia('(prefers-reduced-motion: reduce)');
 let visible=false,played=false,active=null,token=0,timer=0,failed=false;
 const allowed=()=>visible&&!document.hidden&&!reduce.matches&&!document.documentElement.classList.contains('economy')&&navigator.connection?.saveData!==true;
 function stop(){
  ++token;clearTimeout(timer);
  if(active){active.remove();active.removeAttribute('src');active=null}
  stage.dataset.motionState='poster';
  button.classList.remove('running');button.hidden=reduce.matches||document.documentElement.classList.contains('economy');
  button.setAttribute('aria-label','Воспроизвести анимацию');button.title='Воспроизвести анимацию';
 }
 function play(){
  if(!allowed()||played||failed||!poster.complete||!poster.naturalWidth)return;
  played=true;
  const px=poster.getBoundingClientRect().width*Math.max(1,devicePixelRatio);
  const tier=px<=640?640:px<=896?896:1024;
  const src=stage.dataset['motion'+tier];if(!src)return;
  const id=++token,img=new Image();active=img;img.alt='';img.className='oi-hero-art oi-hero-moving';img.width=tier;img.height=tier;img.decoding='async';
  stage.dataset.motionState='loading';
  img.addEventListener('load',()=>{
   if(id!==token||!allowed()){stop();return}
   stage.dataset.motionState='playing';stage.dataset.motionTier=String(tier);
   button.hidden=false;button.classList.add('running');button.setAttribute('aria-label','Остановить анимацию');button.title='Остановить анимацию';
   timer=setTimeout(()=>{if(id===token){stage.dataset.motionState='settled';button.classList.remove('running');button.setAttribute('aria-label','Повторить анимацию');button.title='Повторить анимацию'}},2050);
  },{once:true});
  img.addEventListener('error',()=>{if(id===token){failed=true;stop();stage.dataset.motionState='fallback';button.hidden=true}},{once:true});
  stage.append(img);img.src=src;
 }
 function sync(){if(!allowed()){stop();return}if(!played)play()}
 button.onclick=()=>{if(active&&stage.dataset.motionState==='playing'){stop();return}if(!allowed())return;stop();played=false;failed=false;play()};
 poster.addEventListener('load',sync);
 if('IntersectionObserver' in window)new IntersectionObserver(([entry])=>{visible=entry.isIntersecting&&entry.intersectionRatio>=.12;sync()},{threshold:.12}).observe(scene);
 reduce.addEventListener('change',sync);document.addEventListener('visibilitychange',sync);
 navigator.connection?.addEventListener?.('change',sync);
 new MutationObserver(sync).observe(document.documentElement,{attributes:true,attributeFilter:['class']});
 window.addEventListener('pagehide',stop);window.addEventListener('pageshow',sync);
 stop();
})();