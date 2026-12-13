// Small, self-contained result icons. Distinct from the large optical objects.
const shapes={
 acc:'<rect x="7" y="4" width="18" height="24" rx="3"/><path d="M11 10h10M11 15h10M11 20h5m2 3 2 2 5-6"/>',
 hr:'<rect x="4" y="7" width="24" height="19" rx="4"/><circle cx="12" cy="14" r="3"/><path d="M7 22c1-5 9-5 10 0M19 13h5m-5 4h5m-5 4h3"/>',
 management:'<path d="M5 26h23M7 26V15h5v11m4 0V10h5v16m4 0V4h4v22M5 10l9-5 7 1"/>',
 restore:'<path d="M13 5H6v22h15v-5M10 10h7M10 15h3"/><circle cx="22" cy="15" r="7"/><path d="M22 11v4l3 2m-9-9-2 4 5 1"/>',
 reg:'<path d="M6 4h14l6 6v18H6zM20 4v7h6M10 15h12m-12 5h7m3 3h7m-3.5-3.5v7"/>'
};
export function resultIcon(key){
 if(!Object.hasOwn(shapes,key))throw new Error('Unknown result icon: '+key);
 return '<svg class="result-icon" viewBox="0 0 32 32" width="32" height="32" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'+shapes[key]+'</svg>';
}
