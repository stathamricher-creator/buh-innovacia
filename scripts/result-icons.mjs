// Compact optical models. Fixed semantic silhouettes and layered faces.
// No SVG IDs, filters, external references or tiny type.
const R=(x,y,w,h,r,c)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" class="'+c+'"/>';
const P=(d,c)=>'<path d="'+d+'" class="'+c+'"/>';
const C=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" class="'+c+'"/>';
const check=(x,y)=>P('M'+x+' '+y+'l2.5 2.5 5-6','mini-check');
const shapes={
 acc:R(8,5,21,27,4,'mini-depth')+R(5,3,21,27,4,'mini-blue')+R(8,5,18,24,3,'mini-paper')+P('M12 11h10M12 15h10M12 19h8','mini-ink')+C(27,25,7,'mini-depth')+C(27,23.5,6.6,'mini-lime')+check(23.5,23),
 hr:R(4,8,30,22,5,'mini-depth')+R(3,5,30,22,5,'mini-paper')+R(6,9,12,15,3,'mini-blue')+C(12,13,3,'mini-white')+P('M8 21Q8 16 12 16Q16 16 16 21Z','mini-white')+P('M21 12h8M21 16h6M21 20h8','mini-ink')+R(12,2,12,5,2,'mini-lime'),
 management:P('M3 29l6-5h26l-5 8H3Z','mini-depth')+P('M3 27l6-5h26l-5 7H3Z','mini-paper')+
 [10,16,23].map((h,i)=>{const x=7+9*i,y=27-h;return P('M'+(x+6)+' '+y+'l3-2v'+h+'l-3 2Z','mini-depth')+P('M'+x+' '+y+'l3-2h6l-3 2Z','mini-white')+R(x,y,6,h,1.3,i===2?'mini-lime':'mini-blue')}).join(''),
 restore:R(6,4,22,27,4,'mini-depth')+R(4,2,22,27,4,'mini-paper')+P('M9 8h12M9 12h10M9 16h6','mini-ink')+C(25,23,10,'mini-depth')+C(25,21,10,'mini-blue')+C(25,21,7,'mini-paper')+P('M20 20a5 5 0 1 1 1 5M18 17l2 3 3-2M25 17v4l3 2','mini-ink'),
 reg:R(8,6,22,27,4,'mini-depth')+R(4,3,22,27,4,'mini-paper')+P('M9 9h12M9 13h12M9 17h8','mini-ink')+C(27,25,8,'mini-depth')+C(27,23,8,'mini-lime')+P('M23 23h8M27 19v8','mini-check')
};
export function resultIcon(key){
 if(!Object.hasOwn(shapes,key))throw new Error('Unknown result icon: '+key);
 return '<svg class="result-icon optical-mini" viewBox="0 0 36 36" width="36" height="36" aria-hidden="true" focusable="false">'+shapes[key]+'</svg>';
}
