"""Preserve original native artifact archives, not runtime assets.
Only exact authenticated GitHub Actions archives; never unpack or execute contents.
"""
import json,hashlib,os,subprocess,zipfile
from pathlib import Path
repo=os.environ['GITHUB_REPOSITORY']
assert repo=='stathamricher-creator/buh-innovacia'
assert os.environ['GITHUB_REF']=='refs/heads/design/optical-intelligence'
root=Path('docs/optical-native/archives');root.mkdir(parents=True,exist_ok=True)
records=json.loads(Path('docs/optical-native/archive-inputs.json').read_text())
out=[]
for x in records:
    print('Authenticating',x['id'],x['name'],flush=True)
    run=json.loads(subprocess.check_output(['gh','api',f"repos/{repo}/actions/runs/{x['run']}"]))
    assert run['head_sha']==x['head'] and run['head_branch']=='design/optical-intelligence' and run['conclusion']=='success' and run['repository']['full_name']==repo and run['head_repository']['full_name']==repo,(x,run['head_sha'],run['conclusion'])
    listing=json.loads(subprocess.check_output(['gh','api',f"repos/{repo}/actions/runs/{x['run']}/artifacts?per_page=100"]))
    matches=[v for v in listing['artifacts'] if v['id']==x['id']]
    assert len(matches)==1,(x,'missing or duplicate run artifact')
    info=matches[0]
    assert info['name']==x['name'] and info['digest']=='sha256:'+x['digest'] and not info['expired'],(x,info['name'],info['digest'],info['expired'])
    w=info.get('workflow_run')
    if w:assert w['id']==x['run'] and w['head_sha']==x['head'] and w['repository_id']==w['head_repository_id'] and w['head_branch']=='design/optical-intelligence',(x,w)
    dest=root/(x['key']+'.zip')
    if not dest.exists() or hashlib.sha256(dest.read_bytes()).hexdigest()!=x['digest']:
        with dest.open('wb') as f:subprocess.run(['gh','api',f"repos/{repo}/actions/artifacts/{x['id']}/zip"],stdout=f,check=True)
    assert hashlib.sha256(dest.read_bytes()).hexdigest()==x['digest']
    with zipfile.ZipFile(dest) as z:
        entries=z.infolist()
        assert z.testzip() is None
        assert any(e.filename.endswith('.blend') for e in entries),x
        assert all(not e.filename.startswith('/') and '..' not in Path(e.filename).parts for e in entries)
        out.append({**x,'file':dest.name,'bytes':dest.stat().st_size,'files':[{'name':e.filename,'bytes':e.file_size} for e in entries if not e.is_dir()]})
(root/'manifest.json').write_text(json.dumps({'status':'authenticated original source and review archive; not final runtime acceptance','archives':out},indent=2)+'\n')
print(f'Preserved {len(out)} original native archives.')
