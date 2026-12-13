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
