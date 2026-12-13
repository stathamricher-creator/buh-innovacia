// Geometric optical objects: one shared material system, five distinct silhouettes.
// All coordinates live in a 204 x 206 viewBox. No runtime scripts or SVG filters.
const KEYS=['acc','hr','management','restore','reg'];
export const ledgerKeys=Object.freeze(KEYS);
const P={navy:'#092b66',ink:'#173e86',pale:'#d9efff',rim:'#e7f8ff',mid:'#478ed7',lime:'#bdff55',green:'#477b1d',shadow:'#061d4d',white:'#ffffff'};
const g=(content,transform='')=>'<g class="leaf"'+(transform?' transform="'+transform+'"':'')+'>'+content+'</g>';
const rect=(x,y,w,h,rx,fill,stroke='',sw=1)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+rx+'" fill="'+fill+'"'+(stroke?' stroke="'+stroke+'" stroke-width="'+sw+'"':'')+'/>';
const path=(d,fill='none',stroke='',sw=1)=>'<path d="'+d+'" fill="'+fill+'"'+(stroke?' stroke="'+stroke+'" stroke-width="'+sw+'" stroke-linecap="round" stroke-linejoin="round"':'')+'/>';
const circle=(x,y,r,fill,stroke='',sw=1)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+fill+'"'+(stroke?' stroke="'+stroke+'" stroke-width="'+sw+'"':'')+'/>';
const check=(x,y,s=1)=>'<g transform="translate('+x+' '+y+') scale('+s+')">'+path('M-8 0L-2 6 10-7','none',P.navy,3.8)+'</g>';
const mat=(id,name)=>'url(#'+id+'-'+name+')';
export function opticalDefs(id){
  const stops=(name,colors,x1='0%',y1='0%',x2='100%',y2='100%')=>'<linearGradient id="'+id+'-'+name+'" x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'">'+colors.map(([o,c])=>'<stop offset="'+o+'" stop-color="'+c+'"/>').join('')+'</linearGradient>';
  return [
    stops('edge',[[0,'#103576'],[.18,'#5da6e8'],[.38,'#d7f4ff'],[.61,'#2a61af'],[.82,'#a8defa'],[1,'#153e8a']], '0%','0%','100%','0%'),
    stops('face',[[0,'#c4edff'],[.17,'#78bdfa'],[.47,'#2865c8'],[.8,'#143c93'],[1,'#4b91df']]),
    stops('paper',[[0,'#ffffff'],[.36,'#f1faff'],[.78,'#bedbf5'],[1,'#eaf6ff']]),
    stops('accent',[[0,'#f0ffc1'],[.38,'#caff69'],[.82,'#85bf2e'],[1,'#d2ff88']]),
    stops('deep',[[0,'#397fc9'],[.48,'#123a7d'],[1,'#081e4d']]),
    stops('glint',[[0,'#ffffff'],[.48,'#c8edff'],[1,'#6195ce']]),
    '<radialGradient id="'+id+'-ground"><stop stop-color="#092b66" stop-opacity=".28"/><stop offset="1" stop-color="#092b66" stop-opacity="0"/></radialGradient>'
  ].join('');
}
function slab(id,x,y,w,h,r,fill='face',detail=true){
  return rect(x,y+5,w,h,r,mat(id,'edge'),P.navy,.8)+
    rect(x,y,w,h,r,mat(id,fill),P.rim,1.1)+
    (detail?rect(x+3,y+3,w-6,h-6,Math.max(1,r-3),'none',P.white,.65)+
      path('M'+(x+r)+' '+(y+2)+'H'+(x+w-r),'none',mat(id,'glint'),1.4)+
      path('M'+(x+2)+' '+(y+r)+'V'+(y+h-r),'none',P.pale,.8):'');
}
function ground(id){return '<ellipse cx="104" cy="181" rx="82" ry="17" fill="'+mat(id,'ground')+'"/>'}
function ledger(id,detail){
  const m=n=>mat(id,n);
  const rows=detail?[82,96,110,124]:[89,111];
  return g(slab(id,26,34,113,139,14,'deep',detail),'rotate(-12 83 105)')+
    g(slab(id,45,24,112,139,14,'face',detail),'rotate(9 101 93)')+
    g(slab(id,47,37,110,137,13,'paper',detail)+
      rect(61,50,45,7,3,P.navy)+rect(61,62,29,4,2,P.mid)+
      rows.map((y,i)=>path('M61 '+y+'H142','none',P.mid,.9)+rect(61,y-8,20+i*3,3,1,P.ink)+rect(116,y-8,24,3,1,P.ink)).join('')+
      rect(61,143,80,17,5,m('face'))+rect(67,149,22,4,2,P.white)+rect(118,149,17,4,2,P.white),
      'rotate(-6 102 105)')+
    g(circle(157,145,22,m('deep'),P.navy)+circle(157,141,21,m('accent'),P.white,1.5)+check(157,141,1.08));
}
function personnel(id,detail){
  const m=n=>mat(id,n);
  const lines=detail?rect(112,91,36,5,2,P.ink)+rect(112,102,27,4,2,P.mid)+rect(112,112,35,3,1,P.mid):rect(112,96,35,6,2,P.ink)+rect(112,109,26,5,2,P.mid);
  return g(slab(id,30,44,138,99,15,'deep',detail),'rotate(-12 99 94)')+
    g(slab(id,31,57,140,96,15,'paper',detail)+
      rect(45,74,55,62,9,m('face'))+
      circle(72,92,12,P.pale)+path('M52 125Q54 105 72 105Q90 105 93 125Z',P.pale)+
      rect(111,77,43,7,3,P.navy)+lines+
      rect(111,128,40,6,3,m('accent')),'rotate(6 101 105)')+
    g(slab(id,71,30,62,19,7,'accent',false)+rect(91,36,23,5,2,P.green),'rotate(6 102 39)')+
    g(slab(id,136,135,37,34,9,'deep',false)+circle(154,151,9,m('paper'))+check(154,151,.62));
}
function bar(id,x,bottom,w,h,accent=false,detail=true){
  const m=n=>mat(id,n),top=bottom-h,side=12,depth=7;
  return path('M'+(x+w)+' '+top+'l'+side+' -'+depth+'v'+h+'l-'+side+' '+depth+'Z',m(accent?'accent':'deep'),P.rim,.7)+
    path('M'+x+' '+top+'l'+side+' -'+depth+'h'+w+'l-'+side+' '+depth+'Z',m(accent?'accent':'paper'),P.rim,1)+
    rect(x,top,w,h,3,m(accent?'accent':'face'),P.rim,.9)+
    (detail?path('M'+(x+3)+' '+(top+5)+'V'+(bottom-4),'none',P.white,.9):'');
}
function management(id,detail){
  const m=n=>mat(id,n);
  return g(path('M26 150L55 132H181L183 143 154 173H28Z',m('deep'),P.rim,1.1)+path('M26 145L55 125H181L153 159H26Z',m('paper'),P.rim,1.1))+
    g(bar(id,39,144,24,47,false,detail))+
    g(bar(id,73,137,24,71,false,detail))+
    g(bar(id,107,130,24,62,false,detail))+
    g(bar(id,141,123,24,100,true,detail))+
    g(path('M38 81L77 50 112 57 155 18','none',P.navy,5)+path('M38 78L77 47 112 54 155 15','none',P.rim,2.4)+
      circle(38,78,4,m('paper'),P.ink,1)+circle(77,47,4,m('paper'),P.ink,1)+circle(112,54,4,m('paper'),P.ink,1)+circle(155,15,4,m('accent'),P.ink,1));
}
function restoration(id,detail){
  const m=n=>mat(id,n);
  const rows=detail?[70,87,104,121]:[79,103,127];
  return g(slab(id,39,34,112,136,14,'face',detail),'rotate(10 95 102)')+
    g(slab(id,36,40,108,132,13,'paper',detail)+rect(49,52,47,7,3,P.navy)+
      rows.map((y,i)=>rect(49,y,76,13,4,i===1?m('accent'):P.pale)+rect(55,y+4,33,4,2,P.ink)).join(''),
      'rotate(-9 90 106)')+
    g(circle(133,119,45,m('edge'),P.navy,1.2)+circle(133,114,44,m('deep'),P.rim,1.2)+circle(133,114,34,m('paper'),P.rim,1.2)+
      path('M111 104A24 24 0 1 1 111 128','none',P.ink,5)+
      path('M103 96L111 104 121 97','none',P.ink,4)+
      path('M133 100V115L144 123','none',P.ink,4)+
      circle(133,114,3.5,P.navy)+circle(163,146,17,m('accent'),P.rim,1)+check(163,146,.8));
}
function registration(id,detail){
  const m=n=>mat(id,n);
  const fields=(x,y)=>rect(x,y,28,5,2,P.ink)+rect(x,y+11,21,4,2,P.mid)+(detail?rect(x,y+21,28,3,1,P.mid):'');
  return g(slab(id,24,32,70,100,10,'face',detail)+rect(35,47,25,7,3,P.white)+rect(35,61,44,3,1,P.pale)+rect(35,70,32,3,1,P.pale),'rotate(-12 59 82)')+
    g(slab(id,111,30,69,100,10,'face',detail)+rect(122,45,25,7,3,P.white)+rect(122,59,43,3,1,P.pale)+rect(122,68,31,3,1,P.pale),'rotate(11 145 80)')+
    g(path('M58 103V117L102 132 147 117V103','none',P.navy,5)+path('M58 100V114L102 129 147 114V100','none',P.pale,2))+
    g(slab(id,65,68,83,104,12,'paper',detail)+rect(77,83,48,7,3,P.navy)+fields(77,100)+
      rect(77,139,57,19,6,m('accent'))+check(124,148,.65)+rect(82,146,24,4,2,P.green))+
    g(circle(148,151,19,m('edge'),P.navy)+circle(148,148,18,m('accent'),P.rim,1.2)+path('M140 148H156M148 140V156','none',P.navy,3.8));
}
const objects={acc:ledger,hr:personnel,management,restore:restoration,reg:registration};
export function opticalObject(key,id,role){
  if(!KEYS.includes(key))throw new Error('Unknown ledger object: '+key);
  const detail=role!=='tab';
  // Small nav artwork retains the silhouette, not tiny decorative linework.
  return '<g class="ledger-object">'+(role==='page'?ground(id):'')+objects[key](id,detail)+'</g>';
}
