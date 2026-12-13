// Kinetic Ledger: orthographic glass documents with cached optical materials.
// No WebGL dependency; the original poster/video fallback remains in interface.js.
(() => {
  const scene=document.getElementById('scene');
  const button=document.getElementById('replay');
  if(!scene||!button||!window.gsap||!window.ResizeObserver||!window.IntersectionObserver) return;
  const canvas=document.createElement('canvas');
  const ctx=canvas.getContext('2d');
  if(!ctx||!window.Path2D||!ctx.roundRect) return;

  const root=document.documentElement;
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const coarse=matchMedia('(pointer: coarse)');
  const dataSaver=()=>root.classList.contains('economy')||navigator.connection?.saveData===true;
  const WIDTH=800,HEIGHT=760,COUNT=19;
  const TW=536,TH=424;
  const initial={spread:.82,turn:-.12,chart:.34,seal:0,light:0};
  const settled={spread:0,turn:0,chart:1,seal:1,light:0};
  const state={...initial};
  let materials,prism;
  const clamp=(n,lo,hi)=>Math.min(hi,Math.max(lo,n));
  function rect(c,x,y,w,h,r,fill){
    c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=fill;c.fill();
  }
  function line(c,x1,y1,x2,y2,width,color){
    c.beginPath();c.moveTo(x1,y1);c.lineTo(x2,y2);
    c.lineWidth=width;c.strokeStyle=color;c.stroke();
  }
  function gradient(c,x1,y1,x2,y2,stops){
    const g=c.createLinearGradient(x1,y1,x2,y2);
    stops.forEach(([at,color])=>g.addColorStop(at,color));return g;
  }
  function texture(w,h,painter,scale){
    const tex=document.createElement('canvas');
    tex.width=Math.ceil(w*scale);tex.height=Math.ceil(h*scale);
    const c=tex.getContext('2d');
    if(!c) throw new Error('Canvas material unavailable');
    c.scale(scale,scale);c.translate(w/2,h/2);painter(c);
    return tex;
  }
  function outline(c,x,y,w,h,r,width,color){
    c.beginPath();c.roundRect(x,y,w,h,r);c.lineWidth=width;c.strokeStyle=color;c.stroke();
  }
  // Orthographic projection of a rotated sheet and its extruded normal.
  function projectSheet(angle,pitch,yaw,thickness){
    const c=Math.cos(angle),s=Math.sin(angle);
    const cp=Math.cos(pitch),sp=Math.sin(pitch),cy=Math.cos(yaw),sy=Math.sin(yaw);
    return {a:cy*c+sy*sp*s,b:cp*s,c:-cy*s+sy*sp*c,d:cp*c,
      ex:-sy*cp*thickness,ey:sp*thickness};
  }
  function materialFace(c,variant){
    const paper=variant==='report';
    const accent=variant==='accent';
    const faces=paper?
      [[0,'#ffffff'],[.35,'#f1faff'],[.72,'#d7eaff'],[1,'#f8fdff']]:
      accent?[[0,'#f1ffc9'],[.25,'#d6ff82'],[.7,'#81ce35'],[1,'#c7ff64']]:
      variant==='blue2'?[[0,'#0d2b88'],[.26,'#3379da'],[.65,'#103b9f'],[1,'#4e9be8']]:
      [[0,'#194cc2'],[.3,'#77c5fa'],[.57,'#1d4dba'],[1,'#10296f']];
    const rim=gradient(c,-248,-188,250,184,[[0,'#ffffff'],[.22,'#b1e6ff'],[.49,'#3474c3'],[.75,'#eefbff'],[1,'#6da4d4']]);
    // Distinct polished bevel, then face and an inner etched border.
    rect(c,-247,-191,494,382,32,rim);
    rect(c,-242,-186,484,372,28,gradient(c,-240,-185,242,186,faces));
    outline(c,-237,-181,474,362,25,1.3,paper?'#ffffff':'#c6ebff9c');
    const reflection=gradient(c,-240,-180,170,170,[[0,'#ffffff55'],[.24,'#ffffff12'],[.48,'#ffffff00'],[.72,'#ffffff00'],[.94,'#ffffff24'],[1,'#ffffff55']]);
    rect(c,-240,-184,480,368,27,reflection);
    const facet=gradient(c,-240,-184,240,-184,[[0,'#ffffff00'],[.12,'#ffffffb0'],[.46,'#ffffff36'],[.85,'#ffffff70'],[1,'#ffffff00']]);
    rect(c,-218,-183,436,2,1,facet);
    line(c,-238,-155,-238,151,1.3,'#e5f7ff70');
    if(paper){
      rect(c,-204,-145,145,13,6,'#0a285b');
      rect(c,-204,-120,94,7,3,'#6080a7');
      rect(c,-204,-96,62,4,2,'#9bb5d3');
      rect(c,-203,-72,406,196,10,'#ffffff42');
      outline(c,-203,-72,406,196,10,1,'#a9c5e0');
      line(c,-185,-54,-185,116,1.2,'#7896ba');
      for(let i=0;i<5;i++){
        const y=-36+i*38;
        line(c,-200,y,200,y,1,'#7896ba68');
        rect(c,-200,y-12,18+(i%3)*7,3,1.5,'#54759b');
      }
      line(c,-200,117,200,117,1.4,'#5378a2');
      for(let i=0;i<6;i++) rect(c,-119+i*52,131,18,3,1.5,'#7894b4');
      rect(c,-200,155,400,1,0,'#a4bdd2');
    }else{
      const ink=accent?'#35682788':'#d6f1ff9c';
      outline(c,-213,-153,426,306,14,1.2,ink);
      rect(c,-192,-128,125,8,4,ink);
      rect(c,-192,-111,74,4,2,ink);
      for(let n=0;n<8;n++){
        const y=-75+n*26;
        line(c,-192,y,192,y,1,ink);
        rect(c,-192,y-8,42+(n%3)*21,3,1.5,ink);
        rect(c,141,y-8,45-(n%3)*7,3,1.5,ink);
      }
    }
  }
  function buildMaterials(scale){
    const edge=(accent=false)=>texture(TW,TH,c=>{
      const g=gradient(c,-248,0,248,0,accent?
        [[0,'#427c16'],[.18,'#c8ff6a'],[.54,'#538d24'],[.82,'#e1ff9e'],[1,'#77bc32']]:
        [[0,'#092768'],[.13,'#2464b9'],[.28,'#a3dcff'],[.49,'#1c478e'],[.74,'#447fcb'],[.9,'#d2f4ff'],[1,'#143776']]);
      rect(c,-247,-191,494,382,32,g);
      outline(c,-245,-189,490,378,30,1.1,'#caedff80');
    },scale);
    return {
      faces:['blue1','blue2','accent','report'].map(v=>texture(TW,TH,c=>materialFace(c,v),scale)),
      edge:edge(),accentEdge:edge(true),
      seal:texture(104,104,c=>{
        const g=gradient(c,-47,-45,47,45,[[0,'#366da4'],[.35,'#0e315b'],[1,'#081b3d']]);
        rect(c,-48,-48,96,96,48,g);
        outline(c,-45,-45,90,90,45,1.8,'#92cef4');
        outline(c,-38,-38,76,76,38,1,'#7096bf');
      },scale),
      glint:texture(160,400,c=>{
        const g=gradient(c,-80,0,80,0,[[0,'#ffffff00'],[.35,'#ffffff00'],[.5,'#ffffffb0'],[.65,'#ffffff00'],[1,'#ffffff00']]);
        rect(c,-80,-200,160,400,0,g);
      },1),
      shadow:texture(620,220,c=>{
        c.save();c.scale(1,.31);
        const g=c.createRadialGradient(0,0,0,0,0,300);
        g.addColorStop(0,'#061b5270');g.addColorStop(.46,'#173f8f38');g.addColorStop(1,'#173f8f00');
        c.fillStyle=g;c.fillRect(-310,-310,620,620);c.restore();
      },1)
    };
  }
  // Materials are built at initialization and when crossing a resolution tier,
  // not in the animation loop. The live chart and check are the only vector details.
  function blit(image,w=TW,h=TH){ctx.drawImage(image,-w/2,-h/2,w,h)}
  function drawReport(s){
    const values=[54,92,76,128,152,176];
    const colors=['#3970c7','#3163bd','#2858b1','#2055b6','#1645a1','#133888'];
    values.forEach((v,i)=>{
      const h=Math.max(2,v*s.chart);
      rect(ctx,-119+i*52,116-h,34,h,5,colors[i]);
      rect(ctx,-117+i*52,117-h,30,2,1,'#a5e0ffab');
    });
    if(s.seal>.002){
      ctx.save();
      ctx.translate(155,-112);
      const size=.82+.18*clamp(s.seal,0,1);
      ctx.scale(size,size);
      ctx.globalAlpha=clamp(s.seal*2,0,1);
      blit(materials.seal,104,104);
      ctx.strokeStyle='#c1ff61';ctx.lineWidth=9;
      ctx.lineCap=ctx.lineJoin='round';
      ctx.beginPath();ctx.moveTo(-20,1);
      const p=clamp(s.seal,0,1);
      if(p<.38)ctx.lineTo(-20+14*p/.38,1+15*p/.38);
      else{ctx.lineTo(-6,16);const t=(p-.38)/.62;ctx.lineTo(-6+28*t,16-32*t)}
      ctx.stroke();ctx.restore();
    }
  }
  function smooth(t){t=clamp(t,0,1);return t*t*(3-2*t)}
  // All plate, bar and seal motion has settled by 75% of the cycle.
  // Leave one animation-frame margin before the next moving phase.
  function prismRestDelay(clock,duration){
    return clock>=duration*.75?Math.max(0,duration-clock-17):0;
  }
  function sheetPose(i,spread,turn){
    const u=i/(COUNT-1),fan=smooth(spread);
    // Upper layers settle first; both end states remain exact.
    const local=smooth((spread-.14*u)/(1-.14*u));
    return {
      x:400+Math.sin((u-.5)*5)*local*46+(u-.5)*12,
      y:369+(9-i)*(8.3+8.8*local),
      projection:projectSheet(-.58+turn+(1-u)*local*2.65,.91+.08*fan,.16+.11*fan,8)
    };
  }
  function setSceneTransform(c,width,height){
    c.setTransform(width/WIDTH,0,0,height/HEIGHT,0,0);
    c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';
  }
  function paintGeometry(c,s,dark){
    const spread=clamp(s.spread,0,1);
    c.save();c.translate(400,619+18*spread);c.scale(1+.12*spread,1);
    c.globalAlpha=dark?.66:.83;
    c.drawImage(materials.shadow,-310,-110,620,220);c.restore();
    for(let i=0;i<COUNT;i++){
      const {x,y,projection:p}=sheetPose(i,spread,s.turn);
      const accent=i===4,top=i===COUNT-1;
      c.save();c.translate(x,y);
      c.save();c.translate(p.ex,p.ey);
      c.transform(p.a,p.b,p.c,p.d,0,0);
      c.drawImage(accent?materials.accentEdge:materials.edge,-TW/2,-TH/2,TW,TH);c.restore();
      c.transform(p.a,p.b,p.c,p.d,0,0);
      c.drawImage(materials.faces[top?3:accent?2:i%2],-TW/2,-TH/2,TW,TH);
      c.restore();
    }
  }
  // At rest, composite static geometry once; report feedback is a separate layer.
  let stillLayer=null,stillKey='',lastFrame='';
  function invalidateGeometry(){
    if(stillLayer){stillLayer.width=1;stillLayer.height=1}
    stillLayer=null;stillKey='';
  }
  function paintCachedGeometry(s,dark){
    const stationary=Math.abs(s.spread)<1e-6&&Math.abs(s.turn)<1e-6;
    if(!stationary||canvas.width*canvas.height*4>5*1024*1024){
      paintGeometry(ctx,s,dark);return;
    }
    const key=canvas.width+':'+canvas.height+':'+dark;
    if(stillKey!==key||!stillLayer){
      try{
        invalidateGeometry();
        const layer=document.createElement('canvas');
        layer.width=canvas.width;layer.height=canvas.height;
        const c=layer.getContext('2d');
        if(!c)throw Error('cache context unavailable');
        setSceneTransform(c,layer.width,layer.height);
        paintGeometry(c,{spread:0,turn:0},dark);
        stillLayer=layer;stillKey=key;
      }catch{invalidateGeometry();paintGeometry(ctx,s,dark);return}
    }
    ctx.drawImage(stillLayer,0,0,WIDTH,HEIGHT);
  }
  function draw(override=null,force=false){
    if(prism||!materials)return;
    const s=override||state;
    const dark=root.dataset.theme==='dark';
    const key=[s.spread,s.turn,s.chart,s.seal,s.light].map(v=>v.toFixed(5)).join(':')+dark;
    if(!force&&key===lastFrame)return;
    lastFrame=key;
    setSceneTransform(ctx,canvas.width,canvas.height);
    ctx.clearRect(0,0,WIDTH,HEIGHT);
    paintCachedGeometry(s,dark);
    const {x,y,projection:p}=sheetPose(COUNT-1,clamp(s.spread,0,1),s.turn);
    ctx.save();ctx.translate(x,y);ctx.transform(p.a,p.b,p.c,p.d,0,0);
    drawReport(s);
    const flash=Math.sin(Math.PI*clamp(s.light,0,1))*.18;
    if(flash>0){
      ctx.save();ctx.beginPath();ctx.roundRect(-242,-186,484,372,28);ctx.clip();
      ctx.globalAlpha=flash;ctx.translate(-310+620*s.light,0);ctx.rotate(-.16);
      blit(materials.glint,160,400);ctx.restore();
      ctx.globalAlpha=flash;outline(ctx,-243,-187,486,374,29,2,'#ffffff');
    }
    ctx.restore();
  }
  let tier=0,resizeFrame=0;
  function resize(){
    if(prism)return true;
    const cssWidth=scene.clientWidth;
    if(cssWidth<2)return false;
    const dpr=Math.min(devicePixelRatio||1,coarse.matches?2.25:2.5);
    const width=Math.max(1,Math.min(coarse.matches?1600:1920,Math.ceil(cssWidth*dpr)));
    const height=Math.round(width*HEIGHT/WIDTH);
    const nextTier=width>=1050?2:1.5;
    if(!materials||tier!==nextTier){materials=buildMaterials(nextTier);tier=nextTier;invalidateGeometry()}
    if(canvas.width!==width||canvas.height!==height){invalidateGeometry();canvas.width=width;canvas.height=height}
    draw(reduced.matches||dataSaver()?settled:null,true);
    return true;
  }
  // Do not hide the poster until a valid first Canvas frame has been rendered.
  canvas.className='folio';canvas.setAttribute('aria-hidden','true');
  try{if(!resize())return}catch{return}
  // The class changes the scene dimensions. Keep the validated first frame
  // if rebuilding at the new size is unavailable.
  scene.prepend(canvas);scene.classList.add('interactive');
  try{resize()}catch{/* Retain the first rendered frame. */}
  let visible=false,paused=false,drag=null;
  const loop=gsap.timeline({paused:true,repeat:-1,onUpdate:()=>draw(),defaults:{ease:'power2.inOut'}})
    .to(state,{spread:1,turn:.09,chart:.34,duration:1.45,ease:'sine.inOut'})
    .to(state,{spread:0,turn:0,duration:2.15,ease:'power3.inOut'})
    .to(state,{chart:1,duration:.72,ease:'power3.out'},'-=.22')
    .to(state,{seal:1,light:1,duration:.64,ease:'power2.out'},'-=.12')
    .to(state,{light:0,duration:.2,ease:'none'})
    .to(state,{spread:initial.spread,turn:initial.turn,chart:initial.chart,seal:initial.seal,duration:2.2},'+=1.6');
  // Orthographic Cycles plates. Update transforms only, with no geometry reads in the loop.
  // An unavailable or corrupt plate leaves the interactive canvas intact.
  async function installPrism(){
    if(!scene.dataset?.plates||dataSaver()||matchMedia('(forced-colors: active)').matches)return;
    const load=async src=>{
      const image=new Image();
      image.src=src;
      await image.decode();
      return image;
    };
    const [atlas,seal]=await Promise.all([load(scene.dataset.plates),load(scene.dataset.seal)]);
    if(atlas.naturalWidth!==atlas.naturalHeight||dataSaver())return;
    const stage=document.createElement('div');
    stage.className='prism';
    stage.setAttribute('aria-hidden','true');
    const duration=8200;
    function part(parent,name,image,tile=0){
      const el=document.createElement('div');
      el.className='prism-'+name;
      el.style.backgroundImage='url("'+image.src+'")';
      // Crop the transparent perimeter from each atlas tile (75% remains).
      if(image===atlas)el.style.backgroundPosition=(tile%2?90:10)+'% '+(tile>1?90:10)+'%';
      parent.append(el);
      return el;
    }
    const layers=[
      [[4.9,7.9,-11],[6.6,9.3,-4]],
      [[3.1,4.2,-15],[-5.4,6.3,-27]],
      [[.95,1.7,-9],[6.6,1.3,3]],
      [[-1.2,-.8,-12],[-7.2,-3.3,-23]],
      [[-3.8,-6.1,-11],[1.9,-9.6,-19]]
    ].map(([rest,open],i)=>({rest,open,el:part(stage,'plate',atlas,i===0?0:i===4?2:1)}));
    const bars=part(layers[4].el,'bars',atlas,3);
    const coin=part(stage,'coin',seal);
    let running=false,requested=false,strip=null,frame=0,restTimer=0,clock=0,epoch=0;
    function streamTurn(){
      if(requested||!scene.dataset.spin||navigator.connection?.effectiveType?.endsWith('2g'))return;
      requested=true;
      load(scene.dataset.spin).then(image=>{
        if(image.naturalWidth!==2*image.naturalHeight||dataSaver()||reduced.matches)return;
        strip=part(coin,'strip',image);
        strip.hidden=true;
      }).catch(()=>{});
    }
    function position(el,x,y,r){
      const next='translate3d('+x.toFixed(3)+'%,'+y.toFixed(3)+'%,0) rotate('+r.toFixed(3)+'deg)';
      if(el._pose!==next){el.style.transform=next;el._pose=next}
    }
    function paint(t){
      for(let i=0;i<layers.length;i++){
        const {rest:a,open:b,el}=layers[i];
        const local=t-i*.021;
        const p=smooth((local-.045)/.26)-smooth((local-.39)/.21);
        position(el,(a[0]+(b[0]-a[0])*p)/.75,(a[1]+(b[1]-a[1])*p)/.75,a[2]+(b[2]-a[2])*p);
      }
      const lift=-4*(smooth((t-.23)/.21)-smooth((t-.44)/.25));
      position(bars,lift,lift,0);
      const out=smooth((t-.12)/.2),land=smooth((t-.63)/.118);
      position(coin,24*(out-land),-28*(out-land),10*(out-land));
      const opacity=(1-out+smooth((t-.63)/.052)).toFixed(3);
      if(coin._alpha!==opacity){coin.style.opacity=opacity;coin._alpha=opacity}
      if(strip){
        const index=Math.floor((t-.63)/.0037);
        const spinning=index>=0&&index<32;
        if(strip.hidden===spinning){
          strip.hidden=!spinning;
          coin.style.backgroundSize=spinning?'0% 0%':'100% 100%';
        }
        if(spinning&&strip._index!==index){
          strip.style.backgroundPosition=(index%8)*100/7+'% '+Math.floor(index/8)*100/3+'%';
          strip._index=index;
        }
      }
    }
    // A single visible-time clock keeps hands-on scrubbing and all plates
    // synchronized, including after scrolling away or restoring from bfcache.
    function currentClock(now=performance.now()){
      return running?Math.max(0,now-epoch)%duration:clock;
    }
    function cancelTick(){
      cancelAnimationFrame(frame);frame=0;
      clearTimeout(restTimer);restTimer=0;
    }
    function tick(now){
      frame=0;
      if(!running)return;
      clock=currentClock(now);
      paint(clock/duration);
      const delay=prismRestDelay(clock,duration);
      if(delay>0){
        restTimer=setTimeout(()=>{
          restTimer=0;
          if(running)frame=requestAnimationFrame(tick);
        },delay);
      }else frame=requestAnimationFrame(tick);
    }
    prism={
      time:()=>currentClock(),
      seek(t){
        clock=((t%duration)+duration)%duration;
        epoch=performance.now()-clock;
        paint(clock/duration);
      },
      run(active,still){
        if(active!==running){
          if(!active){
            clock=currentClock();
            running=false;
            cancelTick();
            paint(clock/duration);
          }else{
            running=true;
            epoch=performance.now()-clock;
            streamTurn();
            frame=requestAnimationFrame(tick);
          }
        }
        if(still)this.seek(0);
      },duration
    };
    paint(0);
    scene.prepend(stage);
    scene.classList.add('has-prism');
    sync();
  }
  function sync(){
    const still=reduced.matches||dataSaver();
    const run=!still&&!paused&&visible&&!document.hidden&&!drag?.active;
    loop.paused(!run||!!prism);
    prism?.run(run,still);
    if(still)draw(settled);else if(visible&&!document.hidden)draw();
    button.hidden=still;
    button.classList.toggle('running',!paused&&!still);
    button.title=paused?'Включить анимацию':'Приостановить анимацию';
    button.setAttribute('aria-label',button.title);
  }
  function scheduleResize(){
    if(resizeFrame)return;
    resizeFrame=requestAnimationFrame(()=>{resizeFrame=0;try{resize()}catch{/* Keep the current frame. */}});
  }
  new ResizeObserver(scheduleResize).observe(scene);
  coarse.addEventListener('change',scheduleResize);
  button.onclick=()=>{paused=!paused;sync()};
  canvas.onpointerdown=e=>{
    if(button.hidden||!e.isPrimary||e.button!==0)return;
    drag={x:e.clientX,y:e.clientY,time:prism?prism.time():loop.time(),pointer:e.pointerId,active:e.pointerType==='mouse'};
    if(drag.active){try{canvas.setPointerCapture(e.pointerId)}catch{drag=null;return}sync()}
  };
  canvas.onpointermove=e=>{
    if(!drag||drag.pointer!==e.pointerId)return;
    const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
    if(!drag.active){
      if(Math.abs(dy)>10&&Math.abs(dy)>Math.abs(dx)){drag=null;return}
      if(Math.abs(dx)<9||Math.abs(dx)<Math.abs(dy)*1.3)return;
      drag.active=true;try{canvas.setPointerCapture(e.pointerId)}catch{drag=null;return}sync();
    }
    if(prism){prism.seek(drag.time+dx*prism.duration/Math.max(1,canvas.clientWidth));return}
    loop.time(gsap.utils.wrap(0,loop.duration(),drag.time+dx*loop.duration()/Math.max(1,canvas.clientWidth)));
  };
  function endDrag(e){if(!drag||e.pointerId!==drag.pointer)return;drag=null;sync()}
  canvas.onlostpointercapture=endDrag;
  canvas.onpointercancel=endDrag;
  canvas.onpointerup=endDrag;
  document.addEventListener('visibilitychange',sync);
  reduced.addEventListener('change',sync);
  navigator.connection?.addEventListener?.('change',sync);
  new MutationObserver(sync).observe(root,{attributes:true,attributeFilter:['class','data-theme']});
  window.addEventListener('pageshow',()=>{scheduleResize();sync()});
  new IntersectionObserver(([entry])=>{visible=entry.isIntersecting&&entry.intersectionRatio>=.12;sync()},{threshold:.12}).observe(scene);
  sync();
  installPrism().catch(()=>{});
})();
