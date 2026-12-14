// One packed video texture, RGB premultiplied by alpha, right half contains alpha.
// Static poster remains mounted; one owner, one-shot, no persistent frame loop.
(()=>{
 const p=document.querySelector('picture[data-oi-video640]');if(!p)return;
 const poster=p.querySelector('img'),wrap=p.parentElement,reduce=matchMedia('(prefers-reduced-motion: reduce)');
 let ready=false,visible=false,started=false,video=null,canvas=null,gl=null,tex=null,program=null,buffer=null,cb=0,raf=0,token=0,last=-1,frames=0,deadline=0;
 let sample=[];
 const allowed=()=>ready&&visible&&!reduce.matches&&!document.hidden&&!document.documentElement.classList.contains('economy')&&navigator.connection?.saveData!==true;
 p.dataset.motionState='idle';
 function stop(state='poster'){
  ++token;clearTimeout(deadline);cancelAnimationFrame(raf);
  if(video){if(cb&&video.cancelVideoFrameCallback)video.cancelVideoFrameCallback(cb);video.pause();video.removeAttribute('src');video.load();video.remove();video=null}
  if(gl){if(tex)gl.deleteTexture(tex);if(buffer)gl.deleteBuffer(buffer);if(program)gl.deleteProgram(program);gl.getExtension('WEBGL_lose_context')?.loseContext()}
  if(canvas){canvas.remove();canvas.width=1;canvas.height=1;canvas=null}
  gl=tex=buffer=program=null;p.dataset.motionState=state;
 }
 function update(){
  if(!allowed()){if(started&&p.dataset.motionState!=='complete')stop();return}
  if(started||!poster.complete||!poster.naturalWidth)return;
  started=true;const px=poster.getBoundingClientRect().width*Math.max(1,devicePixelRatio),tier=px<=640?640:896;
  const src=p.dataset['oiVideo'+tier];if(!src){stop('unavailable');return}
  const id=++token;p.dataset.frames='0';
  canvas=document.createElement('canvas');canvas.width=canvas.height=tier;canvas.className='oi-motion-art oi-motion-image';
  canvas.setAttribute('aria-hidden','true');
  gl=canvas.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:false,preserveDrawingBuffer:false,powerPreference:'low-power'});
  if(!gl){stop('unavailable');return}
  function shader(type,source){const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s}
  try{
   const vs=shader(gl.VERTEX_SHADER,'attribute vec2 pos; varying vec2 uv; void main(){uv=vec2((pos.x+1.0)*0.5,(1.0-pos.y)*0.5);gl_Position=vec4(pos,0.0,1.0);}');
   const fs=shader(gl.FRAGMENT_SHADER,'precision mediump float; uniform sampler2D frame; uniform float edge; varying vec2 uv; void main(){float x=clamp(uv.x*0.5,edge,0.5-edge); vec3 rgb=texture2D(frame,vec2(x,uv.y)).rgb; vec3 mask=texture2D(frame,vec2(x+0.5,uv.y)).rgb; float a=(mask.r+mask.g+mask.b)/3.0;gl_FragColor=vec4(min(rgb,vec3(a)),a);}');
   program=gl.createProgram();gl.attachShader(program,vs);gl.attachShader(program,fs);gl.linkProgram(program);
   gl.deleteShader(vs);gl.deleteShader(fs);
   if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error('link');
   gl.useProgram(program);buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
   const loc=gl.getAttribLocation(program,'pos');gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
   tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
   gl.uniform1i(gl.getUniformLocation(program,'frame'),0);gl.uniform1f(gl.getUniformLocation(program,'edge'),.25/tier);
   gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.viewport(0,0,tier,tier);
   gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,tier*2,tier,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
  }catch{stop('unavailable');return}
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();if(id===token)stop('unavailable')},{once:true});
  p.after(canvas);video=document.createElement('video');video.className='oi-packed-video';video.muted=true;video.defaultMuted=true;video.playsInline=true;video.preload='auto';video.setAttribute('aria-hidden','true');video.tabIndex=-1;wrap.append(video);
  if(!video.canPlayType('video/mp4')){stop('unavailable');return}
  p.dataset.motionState='loading';p.dataset.motionTier=String(tier);
  function draw(now,metadata){
   if(id!==token||!allowed()||!video||!gl)return;
   if(video.readyState>=2&&video.currentTime!==last){
    try{
     if(video.videoWidth!==tier*2||video.videoHeight!==tier)throw Error('wrong video dimensions');
     const begin=performance.now();
     gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,video);
     gl.drawArrays(gl.TRIANGLE_STRIP,0,4);last=video.currentTime;frames++;
     sample.push({time:last,presented:metadata?.presentedFrames??null,uploadDrawMs:performance.now()-begin});
     p.dataset.frames=String(frames);p.dataset.motionState='playing';
    }catch{stop('unavailable');return}
   }
   schedule();
  }
  function schedule(){if(!video||id!==token)return;if(video.requestVideoFrameCallback)cb=video.requestVideoFrameCallback(draw);else raf=requestAnimationFrame(draw)}
  video.addEventListener('ended',()=>{if(id===token){p.dataset.motionTrace=JSON.stringify(sample);stop('complete')}},{once:true});
  video.addEventListener('error',()=>{if(id===token)stop('unavailable')},{once:true});
  deadline=setTimeout(()=>{if(id===token)stop('unavailable')},12000);video.src=src;video.play().then(schedule).catch(()=>{if(id===token)stop('unavailable')});
 }
 const release=async()=>{try{await poster.decode()}catch{return}requestAnimationFrame(()=>requestAnimationFrame(()=>{ready=true;update()}))};
 if(document.readyState==='complete')release();else window.addEventListener('load',release,{once:true});
 if('IntersectionObserver' in window)new IntersectionObserver(([e])=>{visible=e.isIntersecting&&e.intersectionRatio>=.25;update()},{threshold:.25}).observe(wrap);
 reduce.addEventListener('change',update);document.addEventListener('visibilitychange',update);navigator.connection?.addEventListener?.('change',update);
 new MutationObserver(update).observe(document.documentElement,{attributes:true,attributeFilter:['class']});window.addEventListener('pagehide',()=>stop());
})();