import {createHash} from 'node:crypto';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const html=readFileSync(new URL('../index.html',import.meta.url),'utf8');
test('calendar is an explicitly illustrative static fallback with three scenarios',()=>{
 const board=html.match(/<div class="clarity-board"[\s\S]*?<\/section>/)[0];
 assert.match(board,/Учебный пример/);
 assert.match(board,/не прогноз и не данные клиентов/);
 const cases=[...board.matchAll(/<article id="clarity-(gap|early|later)"[\s\S]*?<\/article>/g)];
 assert.equal(cases.length,3);
 for(const [,key] of cases){
  const panel=cases.find(x=>x[1]===key)[0];
  assert.match(panel,/80 000 ₽/);
  assert.match(panel,/<dl class="clarity-balances">/);
  assert.doesNotMatch(panel,/<article[^>]*\shidden/);
  assert.ok(board.includes('aria-controls="clarity-'+key+'"'));
 }
 assert.match(cases[0][0],/−20 000 ₽/);
});
test('new chapters use only real existing destinations',()=>{
 const format=html.match(/<section class="formats-section"[\s\S]*?<\/section>/);
 // Class list contains the shared wrap and spacing utilities.
 const section=format?.[0]||html.match(/<section class="formats-section[^"]*"[\s\S]*?<\/section>/)[0];
 assert.match(section,/href="\.\/buhgalterskoe-obsluzhivanie\.html"/);
 assert.match(section,/href="#choose-service"/);
});

test('chart geometry matches the explicitly stated example balances',()=>{
 const scenarios={gap:[40,40,-20,-20,80,80],early:[40,140,80,80,80,80],later:[40,40,40,40,140,80]};
 for(const [key,values] of Object.entries(scenarios)){
  const panel=html.match(new RegExp('<article id="clarity-'+key+'"[\\s\\S]*?</article>'))[0];
  const points=[...panel.matchAll(/<circle class="clarity-(?:negative|point)" cx="([^"]+)" cy="([^"]+)"/g)];
  assert.equal(points.length,6);
  for(let i=0;i<6;i++){
   assert.ok(Math.abs((159-Number(points[i][2]))/.8-values[i])<.001);
  }
  assert.equal(values.at(-1),80);
 }
});
test('new format artwork resolves materials within each SVG',()=>{
 const section=html.match(/<section class="formats-section[^"]*"[\s\S]*?<\/section>/)[0];
 for(const [svg] of section.matchAll(/<svg\b[\s\S]*?<\/svg>/g)){
  const ids=[...svg.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1]);
  const refs=[...svg.matchAll(/url\(#([^)]+)\)/g)].map(x=>x[1]);
  for(const id of refs)assert.ok(ids.includes(id),id);
 }
});

test('deliverables are generated from catalog outcomes and have five existing links',()=>{
 const chapter=html.match(/<section class="delivery-section[^"]*"[\s\S]*?<\/section>/)[0];
 const rows=chapter.match(/<!-- RESULTS START -->[\s\S]*?<!-- RESULTS END -->/)[0];
 assert.equal((rows.match(/<li>/g)||[]).length,5);
 assert.equal((rows.match(/class="result-icon optical-mini"/g)||[]).length,5);
 for(const slug of ['buhgalterskoe-obsluzhivanie','kadrovoe-obsluzhivanie','upravlencheskiy-uchet','vosstanovlenie-ucheta','registraciya-ooo-ip'])assert.ok(rows.includes('href="./'+slug+'.html"'));
 assert.match(chapter,/href="#prepare"/);
 assert.match(chapter,/href="#max"/);
});

test('studio scenes have unique local materials and one financial module',()=>{
 for(const cls of ['phase studio-calendar','finance-orbit-art']){
  const svg=html.match(new RegExp('<svg class="'+cls+'"[\\s\\S]*?</svg>'))[0];
  const ids=[...svg.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1]);
  const refs=[...svg.matchAll(/url\(#([^)]+)\)/g)].map(x=>x[1]);
  assert.equal(new Set(ids).size,ids.length);
  for(const id of refs)assert.ok(ids.includes(id),id);
  assert.doesNotMatch(svg,/<filter|<script/);
 }
 assert.equal((html.match(/class="finance-orbit-art"/g)||[]).length,1);
});

test('Cycles artwork retains SVG fallback and a bounded WebP budget',()=>{
 let bytes=0;
 for(const [name,count] of [['board',1],['dates',1],['turn',2]]){
  const file='media/studio-'+name+'.webp';
  assert.equal(html.split('data-src="./'+file+'?v=').length-1,count);
  const buffer=readFileSync(new URL('../'+file,import.meta.url));
  assert.equal(buffer.toString('ascii',8,12),'WEBP');
  bytes+=buffer.length;
 }
 assert.equal((html.match(/data-studio=/g)||[]).length,4);
 assert.ok(bytes<450*1024,'Studio images total '+bytes);
 assert.match(html,/class="finance-piece finance-bars"/);
 assert.match(html,/class="part studio-piece studio-calendar-days"/);
});

test('Cycles packs are local, versioned and fit their transfer budgets',()=>{
 const js=readFileSync(new URL('../theme.js',import.meta.url),'utf8');
 const server=readFileSync(new URL('../server.mjs',import.meta.url),'utf8');
 let total=0;
 for(const [name,max] of Object.entries({hero:280000,seal:40000,motion:460000,acc:90000,hr:100000,management:90000,restore:90000,reg:90000,tabs:55000})){
  const path='media/prism-'+name+'.webp',buffer=readFileSync(new URL('../'+path,import.meta.url));
  assert.equal(buffer.toString('ascii',8,12),'WEBP');
  const versioned='./'+path+'?v='+createHash('sha256').update(buffer).digest('hex').slice(0,12);
  if(['hero','seal','motion'].includes(name))assert.ok(!(html+js).includes(versioned),'archived hero atlas must not load');
  else assert.ok((html+js).includes(versioned));
  assert.ok(server.includes("'/"+path+"'"));
  assert.ok(buffer.length<max,path);total+=buffer.length;
 }
 assert.ok(total<1050000);
});

test('format artworks are distinct optical compositions with local gradients and no filters',()=>{
 const section=html.match(/<section class="formats-section[^"]*"[^>]*>[\s\S]*?<\/section>/)[0];
 const artworks=[...section.matchAll(/<svg\b[\s\S]*?<\/svg>/g)].map(x=>x[0]);
 assert.equal(artworks.length,2);
 const ids=new Set();
 for(const svg of artworks){
  assert.match(svg,/radialGradient/);assert.match(svg,/class="leaf"/);
  assert.doesNotMatch(svg,/<filter|<script|<image/);
  for(const [,id] of svg.matchAll(/\bid="([^"]+)"/g)){assert.ok(!ids.has(id),id);ids.add(id)}
 }
 assert.match(artworks[0],/fmt-regular-edge/);assert.match(artworks[1],/fmt-specific-lens/);
});

test('optical icon family has five distinct local, accessible-by-context marks',async()=>{
 const {resultIcon}=await import('../scripts/result-icons.mjs');
 const icons=['acc','hr','management','restore','reg'].map(resultIcon);
 assert.equal(new Set(icons).size,5);
 for(const svg of icons){
  assert.match(svg,/viewBox="0 0 36 36"/);
  assert.match(svg,/aria-hidden="true" focusable="false"/);
  assert.match(svg,/mini-glint/);
  assert.doesNotMatch(svg,/<filter|<image|<text|\bid=|\bhref=/);
 }
 assert.throws(()=>resultIcon('unknown'));
});

test('large service scenes have real 960px source tiles and bounded local assets',()=>{
 const js=readFileSync(new URL('../theme.js',import.meta.url),'utf8');const server=readFileSync(new URL('../server.mjs',import.meta.url),'utf8');let bytes=0;
 for(const [key,count] of Object.entries({acc:2,hr:4,management:6,restore:2,reg:3})){
  const path='media/retina-'+key+'.webp',buffer=readFileSync(new URL('../'+path,import.meta.url));
  assert.equal(buffer.toString('ascii',8,12),'WEBP');assert.equal(buffer.toString('ascii',12,16),'VP8X');
  assert.equal(buffer.readUIntLE(24,3)+1,960);assert.equal(buffer.readUIntLE(27,3)+1,960*count);
  assert.ok(buffer.length<=240000,path);bytes+=buffer.length;
  assert.ok(js.includes('./'+path+'?v='+createHash('sha256').update(buffer).digest('hex').slice(0,12)));assert.ok(server.includes("'/"+path+"'"));
 }assert.ok(bytes<=1200000);
});
