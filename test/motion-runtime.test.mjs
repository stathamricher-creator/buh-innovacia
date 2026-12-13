import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
const source=readFileSync(new URL('../theme.js',import.meta.url),'utf8');

function harness(){
 const events=new Map(), queries=new Map(), observers=[], animations=[];
 const listeners=(host={})=>Object.assign(host,{listeners:new Map(),addEventListener(k,f){this.listeners.set(k,f)}});
 const element=(extra={})=>listeners({dataset:{},attrs:{},style:{removeProperty(){},setProperty(){}},classList:{contains:()=>false,add(){},remove(){},toggle(){}},
  setAttribute(k,v){this.attrs[k]=v},querySelector(){return null},querySelectorAll(){return []},
  animate(frames,options){const motion={frames,options,canceled:false,cancel(){this.canceled=true;this.oncancel?.()}};animations.push(motion);return motion},...extra});
 const root=element({dataset:{theme:'light'}});
 const button=element(),icon=element(),color=element(),report=element(),row=element(),total=element();
 let sorted=false;
 report.classList.contains=k=>k==='sorted'&&sorted;
 report.querySelectorAll=()=>[row];
 report.querySelector=()=>total;
 const ids={theme:button,themeIcon:icon,report};
 const transitions=[];
 const doc=listeners({documentElement:root,hidden:false,getElementById:id=>ids[id]||null,
  querySelector:q=>q==='meta[name=theme-color]'?color:null,querySelectorAll:()=>[],
  startViewTransition(apply){const entry={apply,skipTransition(){this.skipped=true},finished:Promise.resolve(),ready:Promise.resolve(),updateCallbackDone:Promise.resolve()};transitions.push(entry);return entry}});
 class Observer{constructor(f){this.f=f;observers.push(this)}observe(){}}
 const media=q=>{const m=listeners({matches:false});queries.set(q,m);return m};
 const env=listeners({document:doc,navigator:{userAgent:'test'},matchMedia:media,
  localStorage:{getItem(){return null},setItem(){}},MutationObserver:Observer,
  IntersectionObserver:Observer,requestAnimationFrame:()=>1,cancelAnimationFrame(){},innerHeight:900});
 env.window=env;
 vm.runInNewContext(source,env);
 return {root,button,doc,queries,animations,transitions,report,setSorted(v){sorted=v},events};
}
test('rapid theme changes use latest intent even if an old callback completes late',()=>{
 const h=harness();
 h.button.listeners.get('click')();
 assert.equal(h.transitions.length,1);
 h.button.listeners.get('click')();
 assert.equal(h.transitions[0].skipped,true);
 assert.equal(h.root.dataset.theme,'light');
 h.transitions[0].apply();
 assert.equal(h.root.dataset.theme,'light');
 assert.equal(h.button.attrs['aria-label'],'Включить тёмную тему');
});
test('report state animations replace previous ones and stop on reduced motion',()=>{
 const h=harness();
 h.setSorted(true);h.report.listeners.get('reportchange')();
 assert.equal(h.animations.length,2);
 h.setSorted(false);h.report.listeners.get('reportchange')();
 assert.equal(h.animations[0].canceled,true);
 const pref=h.queries.get('(prefers-reduced-motion: reduce)');
 pref.matches=true;pref.listeners.get('change')();
 assert.ok(h.animations.every(a=>a.canceled));
 const before=h.animations.length;h.report.listeners.get('reportchange')();
 assert.equal(h.animations.length,before);
});
test('hidden document stops active visual effects',()=>{
 const h=harness();
 h.setSorted(true);h.report.listeners.get('reportchange')();
 h.doc.hidden=true;h.doc.listeners.get('visibilitychange')();
 assert.ok(h.animations.every(a=>a.canceled));
});
