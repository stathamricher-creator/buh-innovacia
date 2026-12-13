import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
const source=readFileSync(new URL('../theme.js',import.meta.url),'utf8');

function harness({heroEnabled=false,reduced=false,hash='',scrollY=0}={}){
 const events=new Map(), queries=new Map(), observers=[], animations=[], timers=new Map(),frames=new Map();let timerId=0,frameId=0,now=0;
 const listeners=(host={})=>Object.assign(host,{listeners:new Map(),addEventListener(k,f){this.listeners.set(k,f)}});
 const element=(extra={})=>listeners({dataset:{},attrs:{},style:{values:new Map(),removeProperty(k){this.values.delete(k)},setProperty(k,v,p=''){this.values.set(k,[v,p])},getPropertyValue(k){return this.values.get(k)?.[0]??''},getPropertyPriority(k){return this.values.get(k)?.[1]??''}},classList:{contains:()=>false,add(){},remove(){},toggle(){}},
  setAttribute(k,v){this.attrs[k]=v},querySelector(){return null},querySelectorAll(){return []},
  animate(frames,options){const motion={frames,options,canceled:false,cancel(){this.canceled=true;this.oncancel?.()}};animations.push(motion);return motion},...extra});
 const root=element({dataset:{theme:'light'}});
 const button=element(),icon=element(),color=element(),report=element(),row=element(),total=element();
 let sorted=false;
 report.classList.contains=k=>k==='sorted'&&sorted;
 report.querySelectorAll=()=>[row];
 report.querySelector=()=>total;
 const ids={theme:button,themeIcon:icon,report};
 const headline=element(),lead=element(),actions=element();
 const hero=element({querySelector:q=>({'h1':headline,'.lead':lead,'.actions':actions}[q]||null)});
 const transitions=[];
 const doc=listeners({documentElement:root,hidden:false,getElementById:id=>ids[id]||null,
  querySelector:q=>q==='meta[name=theme-color]'?color:q==='.home-page .hero-copy'&&heroEnabled?hero:null,querySelectorAll:()=>[],
  startViewTransition(apply){const entry={apply,skipTransition(){this.skipped=true},finished:Promise.resolve(),ready:Promise.resolve(),updateCallbackDone:Promise.resolve()};transitions.push(entry);return entry}});
 class Observer{constructor(f){this.f=f;observers.push(this)}observe(){}}
 const media=q=>{const m=listeners({matches:reduced&&q.includes('reduced-motion')});queries.set(q,m);return m};
 const env=listeners({document:doc,navigator:{userAgent:'test'},matchMedia:media,
  localStorage:{getItem(){return null},setItem(){}},MutationObserver:Observer,
  IntersectionObserver:Observer,performance:{now:()=>now},requestAnimationFrame(fn){frames.set(++frameId,fn);return frameId},cancelAnimationFrame(id){frames.delete(id)},setTimeout(fn,ms){timers.set(++timerId,{fn,ms});return timerId},clearTimeout(id){timers.delete(id)},innerHeight:900,location:{hash},scrollY});
 env.window=env;
 vm.runInNewContext(source,env);
 return {root,button,doc,queries,animations,transitions,report,hero,heroTargets:[headline,lead,actions],env,timers,advance(ms){now=ms;const callbacks=[...frames.values()];frames.clear();for(const fn of callbacks)fn(now)},setSorted(v){sorted=v},events};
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
 assert.equal(h.animations[1].canceled,true);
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

test('hero entrance is one-shot, readable throughout and cancels on hide',()=>{
 const h=harness({heroEnabled:true});
 assert.equal(h.hero.dataset.entrance,'running');
 assert.equal(h.animations.length,0);
 assert.deepEqual(h.heroTargets.map(el=>el.style.getPropertyValue('transform')),['translateY(10px)','translateY(8px)','translateY(6px)']);
 assert.deepEqual(h.heroTargets.map(el=>Number(el.style.getPropertyValue('opacity'))),[.88,.9,.94]);
 h.advance(125);
 assert.ok(Number(h.heroTargets[0].style.getPropertyValue('opacity'))>.88);
 assert.ok(Number(h.heroTargets[1].style.getPropertyValue('opacity'))>.9);
 assert.equal(Number(h.heroTargets[2].style.getPropertyValue('opacity')),.94);
 h.doc.hidden=true;h.doc.listeners.get('visibilitychange')();
 assert.equal(h.hero.dataset.entrance,'settled');
 assert.ok(h.heroTargets.every(el=>!el.style.getPropertyValue('opacity')&&!el.style.getPropertyValue('transform')));
 h.doc.hidden=false;h.env.listeners.get('pageshow')();
 assert.equal(h.hero.dataset.entrance,'settled');
 assert.equal(h.timers.size,0);
});
test('hero entrance skips reduced motion, deep links and restored scroll',()=>{
 for(const opts of [{reduced:true},{hash:'#cashflow'},{scrollY:220}]){
  const h=harness({heroEnabled:true,...opts});assert.equal(h.animations.length,0);assert.equal(h.hero.dataset.entrance,'settled');assert.equal(h.timers.size,0);
 }
});

test('forced colors cancels current effects and prevents further animation',()=>{
 const h=harness({heroEnabled:true});
 const forced=h.queries.get('(forced-colors: active)');
 forced.matches=true;forced.listeners.get('change')();
 assert.equal(h.hero.dataset.entrance,'settled');
 assert.ok(h.heroTargets.every(el=>!el.style.getPropertyValue('transform')));
 const before=h.animations.length;h.report.listeners.get('reportchange')();assert.equal(h.animations.length,before);
});

test('hero watchdog releases all visual effects even with stalled frame clock',()=>{
 const h=harness({heroEnabled:true});assert.equal(h.timers.size,1);
 for(const timer of [...h.timers.values()]){assert.ok(timer.ms<=700);timer.fn()}
 assert.equal(h.hero.dataset.entrance,'settled');
 assert.ok(h.heroTargets.every(el=>!el.style.getPropertyValue('opacity')&&!el.style.getPropertyValue('transform')));
 assert.equal(h.timers.size,0);
});
test('hero completes at 540ms and leaves no inline visual effects',()=>{
 const h=harness({heroEnabled:true});
 h.advance(539);assert.equal(h.hero.dataset.entrance,'running');
 h.advance(540);assert.equal(h.hero.dataset.entrance,'settled');
 assert.ok(h.heroTargets.every(el=>!el.style.getPropertyValue('opacity')&&!el.style.getPropertyValue('transform')));
 assert.equal(h.timers.size,0);
});
test('other stalled native animations still release by deadline',()=>{
 const h=harness();h.setSorted(true);h.report.listeners.get('reportchange')();
 assert.equal(h.animations.length,2);
 for(const timer of [...h.timers.values()])timer.fn();
 assert.ok(h.animations.every(a=>a.canceled));assert.equal(h.timers.size,0);
});
test('finished native effects are explicitly detached and release watchdogs',()=>{
 const h=harness();h.setSorted(true);h.report.listeners.get('reportchange')();
 for(const a of h.animations){a.effect={};a.onfinish();assert.equal(a.canceled,true);assert.equal(a.effect,null)}
 assert.equal(h.timers.size,0);
});
