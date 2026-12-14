"""Laboratory regression gate, not a claim about field CWV or INP."""
import argparse,json,statistics,math
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('reports',nargs='+',type=Path);p.add_argument('--out',required=True,type=Path)
p.add_argument('--reference-replay',action='store_true',help='Only for authenticated historic evidence; reports expected rejection without masking failed release gate')
args=p.parse_args()
b=json.loads(Path('docs/optical-lab/vitals-budgets.json').read_text())
rows=[];failures=[];commits=set();engines=set()
for path in args.reports:
 d=json.loads(path.read_text());rows.extend(d['results']);failures.extend(d['failures']);commits.add(d['commit']);engines.add(d['engine'])
assert len(commits)==1 and engines and engines<={'chromium','webkit'},(commits,engines)
expected={(e,w,t,r) for e in engines for w in (390,1440) for t in ('light','dark') for r in (1,2,3)}
actual=[(r['engine'],r['width'],r['theme'],r['rep']) for r in rows]
assert set(actual)==expected and len(actual)==len(expected),'missing or duplicate samples'
if args.reference_replay:
 assert commits=={b['reference_commit']} and failures==[{'key':'webkit-390-light-1','error':'Missing initial LCP'}],failures
else:assert not failures,failures
groups=[];violations=[];unsupported=[]
for e,w,t in sorted({x[:3] for x in expected}):
 key=f'{e}-{w}-{t}';g=[r for r in rows if (r['engine'],r['width'],r['theme'])==(e,w,t)]
 metrics={}
 for i,(name,limit,allow) in enumerate([('lcp_ms',b['LCP_ms'],b['absolute_median_allowance_ms']),('cls',b['CLS'],b['absolute_cls_allowance']),('max_observed_interaction_ms',b['interaction_proxy_ms'],b['absolute_median_allowance_ms'])]):
  values=[r[name] for r in g if r[name] is not None];reference=b['reference_medians'][key][i]
  if not values and name=='cls' and e=='webkit' and all('layout-shift' not in r['raw']['observer']['supported'] for r in g):
   unsupported.append({'group':key,'metric':name,'reason':'API unavailable'});metrics[name]=None;continue
  if len(values)!=3 or not all(isinstance(v,(int,float)) and math.isfinite(v) and v>=0 for v in values):
   violations.append({'group':key,'metric':name,'kind':'missing-or-invalid','values':values});continue
  med=statistics.median(values);mx=max(values)
  metrics[name]={'median':med,'max':mx,'values':values,'reference_median':reference}
  if mx>limit:violations.append({'group':key,'metric':name,'kind':'absolute-lab-budget','observed':mx,'limit':limit})
  if reference is not None:
   ceiling=reference+max(reference*b['relative_median_increase'],allow)
   if med>ceiling:violations.append({'group':key,'metric':name,'kind':'relative-regression','observed':med,'limit':ceiling})
 groups.append({'group':key,'metrics':metrics})
result={'commit':next(iter(commits)),'reference_replay':args.reference_replay,'contexts':len(rows),'groups':groups,'violations':violations,'unsupported':unsupported,'release_gate':'FAIL' if violations else 'PASS-LAB-ONLY','field_status':'not inferred; interaction proxy is not INP','original_measurement_failures':failures}
args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'contexts':len(rows),'violations':violations,'unsupported':unsupported,'release_gate':result['release_gate']}))
raise SystemExit(2 if violations else 0)
