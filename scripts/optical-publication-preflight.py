"""Audit the exact complete private preview archive; never deploy it."""
import base64, hashlib, io, json, os, re, zipfile
from pathlib import Path, PurePosixPath
from html.parser import HTMLParser
from urllib.parse import urlsplit, parse_qs, unquote
from PIL import Image
ARCHIVE=Path(os.environ['PREVIEW_ARCHIVE'])
EXPECTED='c462d9b5e3b375989a294d9686b6d1ae67885a0e92fa739626ad5c726251d710'
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(ARCHIVE.read_bytes())==EXPECTED
out=Path(os.environ.get('OUT','release-preflight'));out.mkdir(exist_ok=True,parents=True)
class Page(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.tags=[]
 def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
 def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs)
rows=[];fails=[]
def check(ok,label,detail=None):
 rows.append({'check':label,'pass':bool(ok),'detail':detail})
 if not ok:fails.append(label)
with zipfile.ZipFile(ARCHIVE) as z:
 names=set(z.namelist());check(len(names)==len(z.namelist()),'No duplicate ZIP entries')
 check(all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts for n in names),'Safe ZIP paths')
 check(not any(n.split('/')[0] in ('.git','.env','docs','test','scripts','server.mjs','node_modules') or n.endswith(('.sqlite','.blend','.pem','.key')) for n in names),'No source vault, database, credentials or server files')
 m=json.loads(z.read('preview-manifest.json'))
 check(m['base']=='d30fdeb80ba12573aefcdefd8969ee1a7e36ca87','Exact preview source revision')
 check(len(m['pages'])==8 and len(m['assets'])==30,'All eight pages and 30 new assets')
 for a in m['assets']:
  b=z.read(a['file']);check(sha(b)==a['sha256'] and len(b)==a['bytes'],'Manifest '+a['file'])
 motions=[]
 for name in ['media/oi3-preview/hero-v8-896.webp','media/oi3-preview/accounting-896-q92-min.webp','media/oi3-preview/hr-896-q92-min.webp','media/oi3-preview/restore-896-q92-min.webp','media/oi3-preview/registration-896-q92-min.webp','media/oi3-management-896-q86.webp']:
  with Image.open(io.BytesIO(z.read(name))) as im:
   total=0;distinct=set()
   for i in range(im.n_frames):
    im.seek(i);im.load();total+=im.info.get('duration',0);distinct.add(sha(im.convert('RGBA').tobytes()))
   check(im.size==(896,896) and len(distinct)>=18 and total==(2000 if 'hero-v8' in name else 1500),'Actual distinct frames '+name,{'frames':im.n_frames,'distinct':len(distinct),'duration':total})
   motions.append({'file':name,'frames':im.n_frames,'duration_ms':total})
 for name in m['pages']:
  raw=z.read(name).decode();parser=Page();parser.feed(raw)
  tags=parser.tags
  ids=[a['id'] for _,a in tags if 'id' in a]
  check(len(ids)==len(set(ids)),name+' unique IDs')
  check(any(t=='meta' and a.get('name')=='robots' and 'noindex' in a.get('content','') for t,a in tags),name+' private preview noindex')
  csp=next(a['content'] for t,a in tags if t=='meta' and a.get('http-equiv')=='Content-Security-Policy')
  rules=set(csp.split('; '))
  check({"default-src 'none'","form-action 'none'","connect-src 'none'","object-src 'none'","script-src-attr 'none'","style-src-attr 'none'"}<=rules,name+' static security directives')
  for tag,attrs in tags:
   for key in ('src','href','srcset','data-motion384','data-motion640','data-motion896','data-motion1024'):
    val=attrs.get(key,'')
    if not val:continue
    values=[x.strip().split()[0] for x in val.split(',') if x.strip()] if key=='srcset' else [val]
    for v in values:
     u=urlsplit(v)
     if v.startswith('#'):
      if tag=='a':check(unquote(u.fragment) in ids,name+' fragment '+v)
      continue
     if u.scheme or u.netloc:
      if tag=='script' or (tag=='link' and attrs.get('rel')=='stylesheet'):check(False,name+' remote executable '+v)
      continue
     if not u.path:continue
     path=unquote(u.path)
     if path.startswith('./'):path=path[2:]
     if path=='':path='index.html' # relative directory home link, not a missing file
     if path.startswith('/'):continue
     check(path in names,name+' local reference '+path)
     if path not in names:continue
     blob=z.read(path);finger=parse_qs(u.query).get('v')
     if finger:check(finger==[sha(blob)[:12]],name+' fingerprint '+path)
     if tag=='script' and key=='src' or tag=='link' and attrs.get('rel')=='stylesheet' and key=='href':
      expected='sha384-'+base64.b64encode(hashlib.sha384(blob).digest()).decode()
      check(attrs.get('integrity')==expected and attrs.get('crossorigin')=='anonymous',name+' SRI '+path)
   if tag=='a' and attrs.get('href','').startswith('./'):
    target=urlsplit(attrs['href']);target_name=target.path[2:]
    if target.fragment and target_name in m['pages']:
     other=Page();other.feed(z.read(target_name).decode())
     check(any(a.get('id')==unquote(target.fragment) for _,a in other.tags),name+' cross-page fragment '+attrs['href'])
  if name not in ('privacy.html','consent.html'):
   check(any(t=='link' and a.get('rel')=='canonical' and a.get('href','').startswith('https://stathamricher-creator.github.io/buh-innovacia/') for t,a in tags),name+' existing static canonical')
 # A private preview is not a production deployment payload.
 report={'source_sha256':EXPECTED,'source_revision':m['base'],'checks':rows,'failed':fails,'motion_assets':motions,'status':'PREVIEW_ONLY','production_ready':False,'blockers':m['known_blockers']}
(out/'archive-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(f'{len(rows)-len(fails)}/{len(rows)} archive checks passed; {len(fails)} failures')
assert not fails,fails
