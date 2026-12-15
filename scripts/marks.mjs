// Artwork is inline so each moving layer is addressable without loading a second file.
import { opticalDefs, opticalObject } from './ledger-art.mjs';
import { compactServiceIcon } from './optical-micro-icons.mjs';

export function mark(key,role) {
  if (role==='tab') return compactServiceIcon(key,'tab');
  if (role==='page' && key==='management') {
    return `<div class="oi-motion-wrap" data-oi-service-motion><picture class="oi-native-art" aria-hidden="true" data-motion384="./media/oi3-management-384-q92.webp" data-motion640="./media/oi3-management-640-q92.webp" data-motion896="./media/oi3-management-896-q86.webp"><source media="(max-width:480px) and (max-resolution:1.5dppx)" srcset="./media/oi3-management-384-poster.webp"><img class="oi-motion-art" src="./media/oi3-management-896-poster.webp" width="896" height="896" alt="" decoding="async" fetchpriority="high"></picture></div>`;
  }
  if (role==='page' && ['acc','hr','restore','reg'].includes(key)) {
    return `<div class="oi-motion-wrap" data-oi-service-motion><picture class="oi-native-art" aria-hidden="true"><source media="(max-width:480px) and (max-resolution:1.5dppx)" srcset="./media/oi3-${key}-384.webp"><img class="oi-motion-art" src="./media/oi3-${key}-896.webp" width="896" height="896" alt="" decoding="async" fetchpriority="high"></picture><template><video class="oi-cinema-film" width="896" height="896" muted playsinline preload="none" disablepictureinpicture aria-hidden="true" tabindex="-1" data-mobile-mp4="./media/oi31-${key}-390-light.mp4" data-mobile-dark-mp4="./media/oi31-${key}-390-dark.mp4" data-mp4="./media/oi31-${key}-1440-light.mp4" data-dark-mp4="./media/oi31-${key}-1440-dark.mp4" data-motion-poster="./media/oi31-${key}-poster.webp" data-auto-light="./media/oi31-${key}-auto-light.webp" data-auto-dark="./media/oi31-${key}-auto-dark.webp"></video></template></div>`;
  }
  const id=role+'-'+key;
  const compact=role==='tab'||role==='row';
  const cls=compact?'service-icon':role==='page'?'service-object':'prop '+key;
  const body=role==='feature'?feature(key,id):opticalObject(key,id,role);
  // Only keep material definitions referenced by the generated geometry.
  const defs=opticalDefs(id).replace(/<(linearGradient|radialGradient) id="([^"]+)"[^>]*>[\s\S]*?<\/\1>/g,
    (definition,tag,name)=>body.includes('url(#'+name+')')?definition:'');
  return `<svg class="${cls}" viewBox="0 0 204 206" aria-hidden="true" focusable="false">
    <defs>${defs}</defs>
    ${body}
  </svg>`;
}

function feature(key,id) {
  const edge = `url(#${id}-edge)`, face = `url(#${id}-face)`, paper = `url(#${id}-paper)`;
  const page = `<rect x="34" y="37" width="114" height="133" rx="9" fill="${paper}" stroke="white" stroke-width="2"/>
    <path d="M49 58H101M49 77H132M49 94H122M49 111H132M49 129H96" stroke="#75a6ef" stroke-width="5"/>`;
  if (key==='loupe') return `<g transform="rotate(-18 100 100)"><g class="leaf">${page}</g></g>
    <g class="leaf" transform="translate(0 0)">
      <path d="M119 118L173 166" stroke="#102eb6" stroke-width="26" stroke-linecap="round"/>
      <path d="M119 112L173 160" stroke="${face}" stroke-width="24" stroke-linecap="round"/>
      <circle cx="92" cy="93" r="52" stroke="${edge}" stroke-width="18" fill="#2278fc"/>
      <circle cx="92" cy="85" r="52" stroke="${face}" stroke-width="15" fill="${paper}"/>
      <circle cx="92" cy="85" r="45" stroke="white" stroke-width="2" fill="none"/>
      <circle cx="92" cy="85" r="30" fill="url(#${id}-accent)" stroke="#efffc2" stroke-width="1.5"/>
      <path d="M78 83L89 94L105 75" stroke="#061d5d" stroke-width="7" stroke-linejoin="round" fill="none"/>
    </g>`;
  if(key==='folder') return `<g transform="rotate(-12 105 104)">
    <path class="leaf" fill="${edge}" d="M15 147V45Q15 34 26 34H79L94 51H158Q171 51 171 64V157H24Z"/>
    <g transform="rotate(12 83 105)"><g class="leaf">${page}</g></g>
    <g transform="translate(16 6) rotate(23 99 114)"><g class="leaf">${page}</g></g>
    <g class="leaf"><path d="M12 151L32 88Q34 80 46 80H185L156 166H23Q7 166 12 151" fill="${edge}"/>
    <path d="M18 146L40 88Q43 80 53 80H185Q195 80 192 90L170 151Q166 162 150 162H26Q12 162 18 146" stroke="#bceaff" fill="${face}"/>
    <path d="M54 101H108L104 112H50Z" fill="url(#${id}-accent)"/><path d="M42 87H179" stroke="#e4f7ff" stroke-width="1.2" stroke-linecap="round"/></g></g>`;
  const points=Array.from({length:48},(_,i)=>{
    const a=i*Math.PI/24,r=i%2?66:76;
    return [Math.round(102+Math.cos(a)*r),Math.round(84+Math.sin(a)*r)].join(',');
  }).join(' ');
  return `<g transform="rotate(12 102 105)">
    <path class="leaf" d="M67 98L38 195L79 178L99 201L119 111Z" fill="#a3e635"/>
    <path class="leaf" d="M80 119L126 200L140 167L172 171L133 96Z" fill="#c6ff6a"/>
    <polygon class="leaf" points="${points}" fill="${edge}" stroke="#89cbff" stroke-width="2"/>
    <g transform="translate(0 -7)"><g class="leaf">
      <polygon points="${points}" fill="${face}" stroke="#78bfff"/>
      <circle cx="102" cy="84" r="57" fill="${paper}" stroke="white" stroke-width="3"/>
      <circle cx="102" cy="84" r="47" fill="none" stroke="#457ff8" stroke-dasharray="2 4" stroke-width="2.5"/><circle cx="102" cy="84" r="42" fill="none" stroke="#b3d5f4" stroke-width="1"/>
      <path d="M76 85L96 103L129 65" stroke="${face}" stroke-width="13" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    </g></g></g>`;
}
