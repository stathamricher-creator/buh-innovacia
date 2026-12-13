import test from 'node:test';
import assert from 'node:assert/strict';
import {mark} from '../scripts/marks.mjs';
import {diagram} from '../scripts/diagrams.mjs';
import {ledgerKeys} from '../scripts/ledger-art.mjs';
import {readFileSync} from 'node:fs';
const ids=s=>[...s.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1]);
const refs=s=>[...s.matchAll(/url\(#([^)]+)\)/g)].map(x=>x[1]);
test('fifteen service artworks are self-contained and use unique namespaced IDs',()=>{
 const all=new Set();
 for(const role of ['tab','row','page'])for(const key of ledgerKeys){
  const svg=mark(key,role),local=ids(svg);
  assert.match(svg,/viewBox="0 0 204 206"/);
  assert.match(svg,/aria-hidden="true" focusable="false"/);
  assert.ok(local.length>=3);
  for(const id of local){assert.ok(!all.has(id),id);all.add(id);assert.ok(id.startsWith(role+'-'+key+'-'))}
  for(const ref of refs(svg))assert.ok(local.includes(ref),ref);
  for(const id of local)assert.ok(refs(svg).includes(id),id);
  assert.doesNotMatch(svg,/<script|<filter|<image|\bhref=/i);
  assert.ok(svg.length<8500);
 }
});
test('service objects have distinct silhouettes and detailed page variants',()=>{
 const bodies=ledgerKeys.map(k=>mark(k,'row').split('</defs>')[1].replace(/url\(#row-[^)]*\)/g,'MATERIAL'));
 assert.equal(new Set(bodies).size,5);
 for(const key of ledgerKeys){
  assert.ok(mark(key,'page').length>mark(key,'tab').length);
  assert.match(mark(key,'page'),/class="ledger-object"/);
 }
});
test('feature artwork references resolve locally',()=>{
 for(const key of ['loupe','folder','emblem']){
  const svg=mark(key,'feature'),local=ids(svg);
  for(const ref of refs(svg))assert.ok(local.includes(ref),ref);
 }
});
test('diagram semantics and plain text descriptions are retained',()=>{
 for(const key of ledgerKeys){
  const html=diagram(key),desc=html.match(/role="img" aria-label="([^"]+)"/)[1];
  assert.ok(html.includes('<p>'+desc+'</p>'));
  assert.match(html,/class="sample">Пример/);
 }
 assert.match(diagram('acc'),/class="ink dash"/);
 assert.match(diagram('management'),/−15 · разрыв/);
 assert.match(diagram('restore'),/>Нет</);
});
test('service outcome and section links originate in the template and generator',()=>{
 const template=readFileSync(new URL('../scripts/service-page-template.html',import.meta.url),'utf8');
 const generator=readFileSync(new URL('../scripts/build-service-pages.mjs',import.meta.url),'utf8');
 assert.match(template,/\{\{outcome\}\}/);
 assert.match(generator,/outcome: escapeHtml\(service\.workflow\.result\)/);
 for(const id of ['serviceMapTitle','service-cases','service-steps','service-contact']){
  assert.ok(template.includes('href="#'+id+'"'));
  assert.ok(template.includes('id="'+id+'"'));
 }
});
