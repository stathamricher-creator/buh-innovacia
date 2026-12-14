"""Content-addressed native v5 cache. Reuse only the exact authenticated, committed inputs/outputs.
No restore keys or generic fallback cache; malformed/missing evidence fails closed to a fresh render.
"""
import argparse,hashlib,json,sys,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
COMMON=['scripts/render-optics.py','scripts/optical-physical-materials.py','scripts/install-render-blender.sh','scripts/optical-native-v5-cache.py','scripts/validate-optical-native-v5.py','media/golos-text-cyrillic-wght-normal.woff2','.github/workflows/optical-native-v5.yml']
TARGETS={'materials':'scripts/render-optical-material-v5.py','desktop':'scripts/render-optical-hero-v5.py','mobile':'scripts/render-optical-hero-v5.py'}
def inputs(target,root=ROOT):
    files=sorted(COMMON+[TARGETS[target]])
    data={'schema':1,'target':target,'blender':'4.3.2','fonttools':'4.55.3','brotli':'1.1.0','pillow':'11.3.0','renderer_device':'CPU','outputs':'native-png-blend-review-webp','inputs':{f:sha(root/f) for f in files}}
    return data,hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def expected(target):
    return {'material-light.png','material-dark.png','material-alpha.png','material-light.blend','material-dark.blend','material-alpha.blend','settings.json','validation.json','light-review.webp','dark-review.webp','alpha-review.webp'} if target=='materials' else {'scene.png','scene.blend','settings.json','validation.json','light-review.webp','dark-review.webp','candidate.webp'}
def verify(directory,target,root=ROOT):
    try:
        record=json.loads((directory/'manifest.json').read_text())
        data,key=inputs(target,root)
        assert record['fingerprint']==key and record['input']==data
        assert record['origin']['repository']=='stathamricher-creator/buh-innovacia'
        assert len(record['origin']['head'])==40 and int(record['origin']['run_id'])>0
        assert set(record['outputs'])==expected(target)
        assert all((directory/n).is_file() and (directory/n).stat().st_size==v['bytes'] and sha(directory/n)==v['sha256'] for n,v in record['outputs'].items())
        assert json.loads((directory/'settings.json').read_text())['blender'].startswith('4.3.2')
        return record
    except (OSError,ValueError,KeyError,TypeError,AssertionError):return None
def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['restore','seal','selftest']);p.add_argument('target',choices=TARGETS);p.add_argument('directory',type=Path);p.add_argument('--head');p.add_argument('--run-id')
    a=p.parse_args()
    if a.mode=='restore':
        archive=ROOT/'docs/optical-native/v5'/a.target
        record=verify(archive,a.target)
        if record is None:print('MISS: exact source or output evidence unavailable');return 2
        a.directory.mkdir(parents=True,exist_ok=True)
        for n in sorted(expected(a.target)|{'manifest.json'}):shutil.copy2(archive/n,a.directory/n)
        print('HIT',record['fingerprint'],record['origin']);return 0
    if a.mode=='seal':
        assert a.head and len(a.head)==40 and a.run_id and int(a.run_id)>0
        data,key=inputs(a.target);files=expected(a.target)
        assert all((a.directory/n).is_file() for n in files)
        record={'input':data,'fingerprint':key,'origin':{'repository':'stathamricher-creator/buh-innovacia','head':a.head,'run_id':a.run_id},'outputs':{n:{'sha256':sha(a.directory/n),'bytes':(a.directory/n).stat().st_size} for n in sorted(files)}}
        (a.directory/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
        assert verify(a.directory,a.target)
        print('SEALED',key);return 0
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)/'repo';root.mkdir()
        data,key=inputs(a.target)
        for f in data['inputs']:
            q=root/f;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/f,q)
        assert inputs(a.target,root)[1]==key
        for f in data['inputs']:
            q=root/f;original=q.read_bytes();q.write_bytes(original+b'\nmutation')
            assert inputs(a.target,root)[1]!=key,f;q.write_bytes(original)
        # Exact sealed render verifies; bit flip and missing output never reuse.
        if (a.directory/'manifest.json').exists():
            assert verify(a.directory,a.target)
            tmp=Path(d)/'outputs';shutil.copytree(a.directory,tmp)
            name=sorted(expected(a.target))[0];q=tmp/name;original=q.read_bytes();q.write_bytes(original+b'x')
            assert verify(tmp,a.target) is None;q.write_bytes(original);assert verify(tmp,a.target)
            q.unlink();assert verify(tmp,a.target) is None
    print('All transitive input mutation and output integrity checks passed');return 0
if __name__=='__main__':sys.exit(main())
