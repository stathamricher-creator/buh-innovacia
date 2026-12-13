// Orthographic projection of a rotating stack. Each sheet has its own edge and surface.
(() => {
  const scene = document.getElementById('scene');
  if (!scene || !window.gsap || !window.ResizeObserver || !window.IntersectionObserver) return;
  const canvas = document.createElement('canvas');
  const ctx = canvas.getContext('2d');
  if (!ctx || !window.Path2D || !ctx.roundRect) return;
  const button = document.getElementById('replay');
  if (!button) return;
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const root=document.documentElement;
  const dataSaver=()=>root.classList.contains('economy') || navigator.connection?.saveData === true;
  const sheet = new Path2D();
  sheet.roundRect(-243,-187,486,374,29);
  const state = {spread:.87, turn:0, seal:1};
  const paint = (x,y,w,h,r,color) => {
    ctx.fillStyle=color;
    ctx.beginPath();
    ctx.roundRect(x,y,w,h,r);
    ctx.fill();
  };
  function glass(colors) {
    const g=ctx.createLinearGradient(-230,-94,227,93);
    colors.forEach((v,i)=>g.addColorStop(i/(colors.length-1),v));
    return g;
  }
  function report() {
    paint(-204,-145,144,16,8,'#0a285b');
    paint(-204,-115,95,9,4,'#6886ad');
    for(let i=0;i<5;i++){
      const y=5+i*30;
      paint(-202,y,391,1.8,1,'#6997db75');
      paint(-202,y-12,54,5,2,'#32609a');
    }
    const ink=glass(['#1231af','#3476ff','#0733d4','#49b2ff']);
    [54,92,76,128,152,176].forEach((v,i)=>{
      const h=v*(1-.38*state.spread);
      paint(-118+i*52,125-h,34,h,6,ink);
    });
    ctx.save();
    ctx.translate(155,-112);
    const scale=.75+.25*state.seal;
    ctx.scale(scale,scale);
    paint(-46,-46,92,92,46,'#072957');
    ctx.strokeStyle='#c1ff61';
    ctx.lineWidth=12;
    ctx.lineCap=ctx.lineJoin='round';
    ctx.beginPath();ctx.moveTo(-20,1);ctx.lineTo(-6,16);ctx.lineTo(22,-16);ctx.stroke();
    ctx.restore();
  }
  function draw(){
    const ratio=canvas.width/800;
    ctx.setTransform(ratio,0,0,ratio,0,0);
    ctx.clearRect(0,0,800,760);
    const {spread,turn}=state;
    for(let i=0;i<=18;i++){
      const u=i/18;
      const a=-.58+turn+(1-u)*spread*3.1;
      const c=Math.cos(a),s=Math.sin(a);
      ctx.save();
      ctx.translate(400+Math.sin((u-.5)*5)*spread*54,380+(9-i)*(9+11*spread));
      ctx.transform(c,.55*s,-s,.55*c,0,0);
      const top=i===18;
      const edge=glass(['#0638c5','#6ef5ff','#eaffff','#1648cd','#08249f','#408dff','#fbffff','#4bd9ff','#032cc2']);
      ctx.fillStyle=edge;
      ctx.translate(s*8,c*8);
      ctx.fill(sheet);
      ctx.translate(-s*8,-c*8);
      ctx.fillStyle=top?glass(['#f8ffff','#dbf3ff','#ffffff','#badaff']):
        i===4? '#b6ff45':glass(['#0054ebee','#082cbdde','#418affc9','#0329a2df','#118dffed']);
      ctx.fill(sheet);
      ctx.strokeStyle=top?'white':'#affaff';
      ctx.lineWidth=top?4:2;
      ctx.stroke(sheet);
      if(top) report();
      else {
        ctx.strokeStyle='#c4faff73';
        ctx.lineWidth=1.6;
        ctx.strokeRect(-214,-155,428,310);
        for(let n=0;n<11;n++) paint(-192,-123+n*24,n%3?203:352,3,1,'#a8e7ff69');
      }
      ctx.restore();
    }
  }
  function resize(){
    const width=Math.max(1,Math.min(1920,Math.ceil(scene.clientWidth*Math.min(devicePixelRatio||1,2.5))));
    const height=Math.round(width*.95);
    if(canvas.width===width && canvas.height===height) return;
    canvas.width=width;
    canvas.height=height;
    draw();
  }
  canvas.className='folio';
  canvas.setAttribute('aria-hidden','true');
  scene.prepend(canvas);
  scene.classList.add('interactive');
  resize();
  let resizeFrame=0;
  new ResizeObserver(()=>{
    if(resizeFrame) return;
    resizeFrame=requestAnimationFrame(()=>{resizeFrame=0;resize()});
  }).observe(scene);
  let visible=false,paused=false,drag;
  const loop=gsap.timeline({paused:true,repeat:-1,onUpdate:draw,defaults:{ease:'power2.inOut'}})
    .to(state,{spread:1,turn:.24,duration:1.9})
    .to(state,{spread:0,turn:0,seal:0,duration:2.6})
    .to(state,{seal:1,duration:.65,ease:'back.out(2)'})
    .to(state,{spread:.87,turn:0,duration:2.8},'+=1.45');
  function sync(){
    const still=reduced.matches||dataSaver();
    loop.paused(still||paused||!visible||document.hidden||!!drag?.active);
    if(still) loop.time(0);
    button.hidden=still;
    button.classList.toggle('running',!paused&&!still);
    button.setAttribute('aria-pressed',String(!paused&&!still));
    button.title=paused?'Включить анимацию':'Приостановить анимацию';
    button.setAttribute('aria-label',button.title);
  }
  button.onclick=()=>{paused=!paused;sync()};
  canvas.onpointerdown=e=>{
    if(button.hidden||!e.isPrimary||e.button!==0)return;
    drag={x:e.clientX,y:e.clientY,time:loop.time(),pointer:e.pointerId,active:e.pointerType==='mouse'};
    if(drag.active){canvas.setPointerCapture(e.pointerId);sync()}
  };
  canvas.onpointermove=e=>{
    if(!drag||drag.pointer!==e.pointerId)return;
    const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
    if(!drag.active){
      if(Math.abs(dy)>10&&Math.abs(dy)>Math.abs(dx)){drag=null;return}
      if(Math.abs(dx)<9||Math.abs(dx)<Math.abs(dy)*1.3)return;
      drag.active=true;canvas.setPointerCapture(e.pointerId);sync();
    }
    loop.time(gsap.utils.wrap(0,loop.duration(),drag.time+dx*8/Math.max(1,canvas.clientWidth)));
  };
  function endDrag(){drag=null;sync()}
  canvas.onlostpointercapture=endDrag;
  canvas.onpointercancel=endDrag;
  canvas.onpointerup=endDrag;
  document.addEventListener('visibilitychange',sync);
  reduced.addEventListener('change',sync);
  navigator.connection?.addEventListener?.('change',sync);
  new MutationObserver(sync).observe(root,{attributes:true,attributeFilter:['class']});
  window.addEventListener('pageshow',sync);
  new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;sync()}).observe(scene);
  sync();
})();
