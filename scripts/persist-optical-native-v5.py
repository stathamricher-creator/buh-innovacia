"""Persist exact native v5 technical outputs; visual acceptance remains independent."""
import importlib.util,json,hashlib,subprocess,io,zipfile,os
from pathlib import Path
repo=os.environ['GITHUB_REPOSITORY'];assert repo=='stathamricher-creator/buh-innovacia' and os.environ['GITHUB_REF']=='refs/heads/design/optical-intelligence'
spec=importlib.util.spec_from_file_location('cache',Path('scripts/optical-native-v5-cache.py'))
cache=importlib.util.module_from_spec(spec);spec.loader.exec_module(cache)
run=49230957435;head='514cc1dd080da4cb2b30022722ceb1b91b6e38b9'
r=json.loads(subprocess.check_output(['gh','api',f'repos/{repo}/actions/runs/{run}']))
assert r['head_sha']==head and r['head_branch']=='design/optical-intelligence' and r['repository']['full_name']==r['head_repository']['full_name']==repo
jobs=json.loads(subprocess.check_output(['gh','api',f'repos/{repo}/actions/runs/{run}/jobs']))['jobs']
listing=json.loads(subprocess.check_output(['gh','api',f'repos/{repo}/actions/runs/{run}/artifacts?per_page=100']))['artifacts']
records=json.loads(Path('docs/optical-native/v5-inputs.json').read_text())
for x in records:
    t=x['target'];assert any(j['name']==f'render ({t})' and j['conclusion']=='success' for j in jobs),x
    matches=[v for v in listing if v['id']==x['id']]
    assert len(matches)==1
    v=matches[0];assert v['name']==x['name'] and v['digest']=='sha256:'+x['digest'] and not v['expired']
    b=subprocess.check_output(['gh','api',f"repos/{repo}/actions/artifacts/{x['id']}/zip"])
    assert hashlib.sha256(b).hexdigest()==x['digest']
    dest=Path('docs/optical-native/v5')/t;dest.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        names=cache.expected(t)|{'manifest.json'}
        assert set(z.namelist())==names and z.testzip() is None
        for n in names:(dest/n).write_bytes(z.read(n))
    m=cache.verify(dest,t);assert m and m['origin']['head']==head and str(m['origin']['run_id'])==str(run)
    (dest/'provenance.json').write_text(json.dumps({**x,'source_run':run,'source_head':head,'status':'technical native output retained, not automatic visual approval'},indent=2)+'\n')
    restore=Path(os.environ['RUNNER_TEMP'])/('restore-'+t)
    subprocess.run(['python3','scripts/optical-native-v5-cache.py','restore',t,str(restore)],check=True)
    subprocess.run(['python3','scripts/optical-native-v5-cache.py','selftest',t,str(restore)],check=True)
    assert all((restore/n).read_bytes()==(dest/n).read_bytes() for n in names)
print('Verified real cache restore without installing Blender for '+', '.join(x['target'] for x in records))
