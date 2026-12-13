import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Script} from 'node:vm';
const read=p=>readFileSync(new URL('../'+p,import.meta.url),'utf8');
test('changed scripts parse',()=>{
 for(const p of ['theme.js','interface.js','chooser.js','folio.js'])new Script(read(p),{filename:p});
});
test('motion respects preferences and preserves authored transforms',()=>{
 const source=read('theme.js');
 assert.match(source,/liveAnimations/);
 assert.match(source,/visibilitychange/);
 assert.match(source,/path\\.ink:not\\(\\.dash\\)/);
 assert.doesNotMatch(source,/clearProps:\s*['"]transform/);
 assert.doesNotMatch(source,/ScrollTrigger\\.refresh/);
});
test('report publishes completed semantic state before motion notification',()=>{
 const source=read('interface.js');
 const from=source.indexOf("const sorted = report.classList.toggle('sorted')");
 const to=source.indexOf("report.dispatchEvent(new Event('reportchange'))",from);
 assert.ok(from>=0&&to>from);
 assert.match(source.slice(from,to),/aria-hidden/);
 assert.match(source.slice(from,to),/aria-labelledby/);
 assert.match(source.slice(from,to),/sceneResult/);
});
test('quiz has bounded back navigation and direction state',()=>{
 const source=read('chooser.js');
 assert.match(source,/if\\(step<=0\\)return/);
 assert.match(source,/dataset\\.direction/);
});
