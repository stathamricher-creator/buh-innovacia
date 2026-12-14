// Optical Intelligence 3: compact service icon family.
// All glyphs share the same 36-unit grid, two material planes, round corners
// and readable silhouettes. Decorative alongside an explicit text label.
const R=(x,y,w,h,r,c)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" class="'+c+'"/>';
const P=(d,c)=>'<path d="'+d+'" class="'+c+'"/>';
const C=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" class="'+c+'"/>';
const plate=()=>R(4,5,28,28,6,'mini-depth')+R(3,3,28,28,6,'mini-blue')+R(6,6,22,22,4,'mini-paper')+P('M8 7h17','mini-glint');
const tick=(x,y)=>P('M'+x+' '+y+'l3 3 6-7','mini-check');
const seal=(x,y)=>C(x+.7,y+1.5,7,'mini-depth')+C(x,y,7,'mini-lime')+tick(x-4,y);
const shapes={
acc:plate()+P('M10 12h13M10 17h13M10 22h7','mini-ink')+seal(26,26),
hr:plate()+C(13,13,4,'mini-blue')+P('M8 23v-2a5 5 0 0 1 10 0v2Z','mini-blue')+P('M21 13h5M21 18h5M21 23h3','mini-ink'),
management:plate()+P('M10 10v14h16','mini-ink')+R(12,18,3.8,5.5,1,'mini-blue')+R(17.5,14,3.8,9.5,1,'mini-blue')+R(23,9,3.8,14.5,1,'mini-lime'),
restore:plate()+P('M9 15a9 9 0 1 1 0 8M9 9v6h6','mini-ink')+P('M18 13v6l4 2','mini-ink')+seal(27,26),
reg:plate()+P('M10 11h13M10 16h10','mini-ink')+R(13,20,12,5,1.5,'mini-blue')+P('M19 18v4','mini-ink')+C(19,17,3,'mini-blue')+C(27,27,6.6,'mini-lime')+P('M24 27h6M27 24v6','mini-check')
};
export function compactServiceIcon(key,role='result'){
  if(!Object.hasOwn(shapes,key))throw new Error('Unknown optical service icon: '+key);
  if(!['result','tab'].includes(role))throw new Error('Unsupported compact role');
  const cls=role==='tab'?'service-icon optical-mini oi-micro':'result-icon optical-mini oi-micro';
  return '<svg class="'+cls+'" viewBox="0 0 36 36" width="36" height="36" aria-hidden="true" focusable="false" data-oi-icon="'+key+'">'+shapes[key]+'</svg>';
}
export function resultIcon(key){return compactServiceIcon(key);}
