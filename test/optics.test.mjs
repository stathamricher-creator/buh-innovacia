import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const read=p=>readFileSync(new URL('../'+p,import.meta.url),'utf8');
const source=read('theme.js');
const body=source.slice(source.indexOf('  function lensNormal('),source.indexOf('  const bar=document.querySelector'));
const normal=new Function(body+';return lensNormal')();
test('rounded lens is neutral in the center and outside the boundary',()=>{
 assert.deepEqual(normal(100,20,200,40,8,5),[128,128]);
 assert.deepEqual(normal(-1,20,200,40,8,5),[128,128]);
 assert.deepEqual(normal(0,0,200,40,8,5),[128,128]);
});
test('rim normals are symmetric and bounded',()=>{
 const left=normal(2.5,20,200,40,8,5),right=normal(197.5,20,200,40,8,5);
 assert.ok(left[0]>128);assert.ok(right[0]<128);
 assert.equal(left[0]+right[0],256);
 const top=normal(100,2.5,200,40,8,5),bottom=normal(100,37.5,200,40,8,5);
 assert.equal(top[1]+bottom[1],256);
 for(let y=0;y<40;y++)for(let x=0;x<200;x++){
  const p=normal(x+.5,y+.5,200,40,8,5);
  assert.ok(p.every(v=>Number.isFinite(v)&&v>=52&&v<=204));
 }
});
test('optics have preference gates, bounded texture and no per-frame regeneration',()=>{
 assert.match(source,/fine\.matches&&!narrow\.matches&&!transparent\.matches&&!forced\.matches/);
 assert.match(source,/640\/bounds\.width,64\/bounds\.height/);
 assert.match(source,/if\(cached===key\)/);
 assert.match(source,/catch\{cached='';delete root\.dataset\.optics\}/);
 const css=read('styles/main.css');
 assert.match(css,/\[data-optics="edge"\]/);
 assert.match(css,/prefers-reduced-transparency:reduce/);
 assert.match(css,/forced-colors:active/);
 assert.match(css,/--glass-filter-mobile/);
});

test('optical material finish is tokenized and no longer repaints on pointer movement',()=>{
 const css=read('styles/main.css'),tokens=read('styles/tokens.css');
 for(const name of ['--living-edge','--living-contact','--living-key','--living-dark-stage'])assert.ok(tokens.includes(name));
 assert.match(css,/var\(--living-edge\)/);
 assert.doesNotMatch(source,/hoverTarget|hoverFrame|--light-x/);
 assert.match(css,/prefers-reduced-transparency:reduce/);
});
