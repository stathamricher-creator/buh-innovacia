// Artwork is inline so each moving layer is addressable without loading a second file.
const symbols = {
  acc: '<path d="M37 18H83L103 38V105H37Z"/><path d="M81 18V40H103M49 51H72M49 67H91M49 83H76"/>',
  hr: '<circle cx="60" cy="42" r="20"/><path d="M19 97Q21 69 60 69T101 97ZM91 27A18 18 0 0 1 91 61M103 69Q120 73 121 94"/>',
  management: '<path d="M26 94V73M51 94V53M76 94V66M101 94V32" stroke-width="15"/><path d="M20 50L50 27L76 40L103 12"/>',
  restore: '<path d="M33 51a39 39 0 1 1 9 37M14 30L30 53L54 37M70 39V61L88 74"/>',
  reg: '<path d="M70 103H30V24H89V45M44 43H67M44 59H56"/><circle cx="90" cy="80" r="27"/><path d="M90 67V93M77 80H103"/>',
};

export function mark(key, role) {
  const id = role + '-' + key;
  const compact = role==='tab'||role==='row';
  const cls = compact ? 'service-icon' : role==='page' ? 'service-object' : 'prop '+key;
  const colors = ['#071881','#0958ea','#64cfff','#2254fa','#0734bf'];
  const count = compact ? 3 : 7;
  const sheets = Array.from({length:count}, (_,i)=>{
    const t=i/(count-1);
    const fill=i===1 ? '#bcff49' : 'url(#'+id+'-edge)';
    return `<g transform="translate(0 ${(1-t)*51}) rotate(${(t-1)*28} 96 82)"><g class="leaf"><rect x="28" y="27" width="136" height="104" rx="19" fill="${fill}" stroke="#c0efff" stroke-width="1.3"/><rect x="28" y="23" width="136" height="103" rx="19" fill="${i===1?'#bcff49':'url(#'+id+'-face)'}" stroke="#90dfff" stroke-width="1.3"/></g></g>`;
  }).join('');
  return `<svg class="${cls}" viewBox="0 0 204 206" aria-hidden="true" focusable="false">
    <defs>
      <linearGradient id="${id}-edge">${colors.map((color,i)=>`<stop offset="${i/4}" stop-color="${color}"/>`).join('')}</linearGradient>
      <linearGradient id="${id}-face" x2=".82" y2="1"><stop stop-color="#65c6ff"/><stop offset=".34" stop-color="#2457fb"/><stop offset=".94" stop-color="#0527a1"/></linearGradient>
      <linearGradient id="${id}-paper" x2="1" y2=".64"><stop stop-color="#fff"/><stop offset=".63" stop-color="#c1e6ff"/><stop offset="1" stop-color="#f8ffff"/></linearGradient>
    </defs>
    ${role==='feature' ? feature(key,id) : `<g transform="translate(0 13) rotate(-13 92 96) skewX(7) scale(.96 .89)">
      ${sheets}
      <g class="leaf"><rect x="28" y="18" width="136" height="104" rx="19" stroke="white" stroke-width="2" fill="url(#${id}-paper)"/>
        <g transform="translate(32 16) scale(.92 .86)" stroke="#0736a7" stroke-width="${compact?11:8}" fill="none" stroke-linecap="round" stroke-linejoin="round">${symbols[key]}</g>
      </g>
    </g>`}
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
      <circle cx="92" cy="85" r="30" fill="#bcff49"/>
      <path d="M78 83L89 94L105 75" stroke="#061d5d" stroke-width="7" stroke-linejoin="round" fill="none"/>
    </g>`;
  if(key==='folder') return `<g transform="rotate(-12 105 104)">
    <path class="leaf" fill="${edge}" d="M15 147V45Q15 34 26 34H79L94 51H158Q171 51 171 64V157H24Z"/>
    <g transform="rotate(12 83 105)"><g class="leaf">${page}</g></g>
    <g transform="translate(16 6) rotate(23 99 114)"><g class="leaf">${page}</g></g>
    <g class="leaf"><path d="M12 151L32 88Q34 80 46 80H185L156 166H23Q7 166 12 151" fill="${edge}"/>
    <path d="M18 146L40 88Q43 80 53 80H185Q195 80 192 90L170 151Q166 162 150 162H26Q12 162 18 146" stroke="#bceaff" fill="${face}"/>
    <path d="M54 101H108L104 112H50Z" fill="#bcff49"/></g></g>`;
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
      <circle cx="102" cy="84" r="47" fill="none" stroke="#457ff8" stroke-dasharray="2 4" stroke-width="4"/>
      <path d="M76 85L96 103L129 65" stroke="${face}" stroke-width="13" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    </g></g></g>`;
}
