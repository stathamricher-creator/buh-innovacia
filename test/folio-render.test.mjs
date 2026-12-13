import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
const source=readFileSync(new URL('../folio.js',import.meta.url),'utf8');

function harness({disabled=false,reduced=false,zero=false}={}){
  const stats={gradients:0,draws:0,paused:null,clears:0};
  const listeners={};
  const queries=new Map();
  const scene={clientWidth:zero?0:600,classList:{add(x){scene.interactive=x==='interactive'}},prepend(c){scene.canvas=c}};
  const button={hidden:true,attributes:{},classList:{toggle(){}},setAttribute(k,v){this.attributes[k]=v}};
  const context=()=>new Proxy({},{
    get(o,k){
      if(k in o)return o[k];
      if(k==='createLinearGradient'||k==='createRadialGradient')return ()=>{stats.gradients++;return {addColorStop(){}}};
      if(k==='drawImage')return ()=>stats.draws++;
      if(k==='clearRect')return ()=>stats.clears++;
      return ()=>{};
    },set(o,k,v){o[k]=v;return true}
  });
  const doc={hidden:false,documentElement:{dataset:{theme:'light'},classList:{contains:()=>false}},getElementById:id=>id==='scene'?scene:button,createElement:()=>({width:300,height:150,clientWidth:600,getContext:()=>disabled?null:context(),setAttribute(){},setPointerCapture(){}}),addEventListener:(k,f)=>listeners[k]=f};
  let update,observer;
  const timeline={to(){return this},paused(v){stats.paused=v;return this},time(){return 0},duration(){return 9}};
  const gsap={timeline(opts){update=opts.onUpdate;return timeline},utils:{wrap:(a,b,x)=>((x-a)%(b-a)+(b-a))%(b-a)+a}};
  class ResizeObserver{constructor(f){this.f=f}observe(){}}
  class IntersectionObserver{constructor(f){observer=f}observe(){}}
  class MutationObserver{observe(){}}
  const env={document:doc,devicePixelRatio:2,gsap,Path2D:class{},ResizeObserver,IntersectionObserver,MutationObserver,
    navigator:{},matchMedia(q){const obj={matches:q.includes('reduced-motion')?reduced:false,addEventListener(){}};queries.set(q,obj);return obj},
    requestAnimationFrame(){return 1},addEventListener(){}};
  env.window=env;
  vm.runInNewContext(source,env);
  return {scene,button,doc,stats,update:()=>update?.(),visible:()=>observer?.([{isIntersecting:true,intersectionRatio:1}]),listeners};
}
test('fallback remains when Canvas is unavailable or unmeasurable',()=>{
  assert.equal(harness({disabled:true}).scene.interactive,undefined);
  assert.equal(harness({zero:true}).scene.interactive,undefined);
});
test('hero renders a first frame and waits for intersection',()=>{
  const h=harness();assert.equal(h.scene.interactive,true);assert.ok(h.stats.draws>0);
  assert.equal(h.stats.paused,true);h.visible();assert.equal(h.stats.paused,false);
  h.button.onclick();assert.equal(h.stats.paused,true);
  assert.equal(h.button.attributes['aria-label'],'Включить анимацию');
});
test('unchanged animation state does not repaint or create material gradients',()=>{
  const h=harness();h.visible();const before={...h.stats};h.update();h.update();
  assert.equal(h.stats.gradients,before.gradients);assert.equal(h.stats.clears,before.clears);
});
test('reduced motion is static and hides playback control',()=>{
  const h=harness({reduced:true});h.visible();assert.equal(h.stats.paused,true);assert.equal(h.button.hidden,true);
});
test('visibility change suspends playback',()=>{
  const h=harness();h.visible();h.doc.hidden=true;h.listeners.visibilitychange();assert.equal(h.stats.paused,true);
});

test('camera projection is bounded, nondegenerate and thickness follows the normal',()=>{
 const start=source.indexOf('  function projectSheet('),end=source.indexOf('  function materialFace',start);
 const project=new Function(source.slice(start,end)+';return projectSheet')();
 for(let a=-Math.PI;a<=Math.PI;a+=.08){
  const p=project(a,.91,.16,8);
  assert.ok(Object.values(p).every(Number.isFinite));
  assert.ok(Math.abs(p.a*p.d-p.b*p.c)>.5);
  assert.ok(Math.abs(p.ex)<3&&p.ey>5&&p.ey<8);
 }
});
