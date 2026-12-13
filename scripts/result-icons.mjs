// Shared optical icon family: consistent 36-unit grid, large semantic marks.
// No IDs, filters, external references, tiny type or raster assets.
const R=(x,y,w,h,r,c)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" class="'+c+'"/>';
const P=(d,c)=>'<path d="'+d+'" class="'+c+'"/>';
const C=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" class="'+c+'"/>';
const check=(x,y)=>P('M'+x+' '+y+'l3 3 6-7','mini-check');
const doc=()=>R(6,5,23,28,4,'mini-depth')+R(3,2,23,28,4,'mini-blue')+R(6,4,19,24,3,'mini-paper')+P('M8 5h14','mini-glint')+P('M10 10h10M10 15h10M10 20h6','mini-ink');
const seal=(x,y,r)=>C(x+1,y+2,r,'mini-depth')+C(x,y,r,'mini-lime')+P('M'+(x-r+2)+' '+(y-2)+'q2 -4 6 -4','mini-glint');
const shapes={
 acc:doc()+seal(26,25,8)+check(22,25),
 hr:R(4,7,30,25,5,'mini-depth')+R(2,4,30,25,5,'mini-paper')+P('M6 6h22','mini-glint')+R(5,9,13,16,3,'mini-blue')+C(11.5,14,3.2,'mini-white')+P('M7 23Q7 17 11.5 17Q16 17 16 23Z','mini-white')+P('M21 12h7M21 17h7M21 22h5','mini-ink')+R(11,2,14,5,2,'mini-lime'),
 management:P('M3 29l6-4h25l-5 8H3Z','mini-depth')+P('M3 27l6-4h25l-5 7H3Z','mini-paper')+
 [10,17,24].map((h,i)=>{const x=5+9*i,y=28-h;return P('M'+(x+6)+' '+y+'l3-2v'+h+'l-3 2Z','mini-depth')+P('M'+x+' '+y+'l3-2h6l-3 2Z','mini-white')+R(x,y,6,h,1.4,i===2?'mini-lime':'mini-blue')+P('M'+(x+1.5)+' '+(y+2)+'v'+(h-4),'mini-glint')}).join(''),
 restore:R(6,4,22,27,4,'mini-depth')+R(3,2,22,27,4,'mini-paper')+P('M7 5h13','mini-glint')+P('M8 10h11M8 15h9','mini-ink')+C(25,24,10,'mini-depth')+C(24,22,10,'mini-blue')+C(24,22,7.3,'mini-paper')+P('M17 18q3-5 8-4','mini-glint')+P('M19.5 21a4.8 4.8 0 1 1 1 5M18 18l1.5 3 3-2M24 19v3l3 2','mini-ink'),
 reg:doc()+seal(26,25,8)+P('M22 25h8M26 21v8','mini-check')
};
export function resultIcon(key){
 if(!Object.hasOwn(shapes,key))throw new Error('Unknown result icon: '+key);
 return '<svg class="result-icon optical-mini" viewBox="0 0 36 36" width="36" height="36" aria-hidden="true" focusable="false">'+shapes[key]+'</svg>';
}
