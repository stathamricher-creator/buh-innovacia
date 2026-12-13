import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
const path=new URL('../theme.js',import.meta.url);
const original=readFileSync(path,'utf8');
let source=original;
for(const key of ['acc','hr','management','restore','reg']){
 const name='retina-'+key+'.webp';
 const hash=createHash('sha256').update(readFileSync(new URL('../media/'+name,import.meta.url))).digest('hex').slice(0,12);
 const pattern=new RegExp('(\\./media/'+name.replace('.','\\.')+'\\?v=)[a-f0-9]{12}','g');
 if([...source.matchAll(pattern)].length!==1)throw Error('Missing or duplicate '+name);
 source=source.replace(pattern,(_,prefix)=>prefix+hash);
}
if(process.argv.includes('--check')){if(source!==original)throw Error('Refresh Retina asset fingerprints')}
else if(source!==original)writeFileSync(path,source);
