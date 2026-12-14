"""Compare complete reports from the same runner. RAF is a scheduling proxy."""
import json
import sys
from pathlib import Path
from statistics import median


def load(path):
    report = json.loads(Path(path).read_text())
    assert not report['failures'] and len(report['results']) == 24
    return report


def config(row):
    return tuple(row[k] for k in ('engine','browser_version','width','height','dpr','theme','rep'))


def group(report):
    return {(r['engine'],r['width'],r['theme'],r['scene']):r for r in report['groups']}


before, after = map(load, sys.argv[1:])
assert before['variant'] == 'baseline' and after['variant'] == 'candidate'
assert before['commit'].startswith('db3ac17f91a7')
assert before['conditions'] == after['conditions']
assert sorted(map(config,before['results'])) == sorted(map(config,after['results']))
a,b = group(before),group(after)
assert a.keys() == b.keys() and len(a) == 24
print('Synthetic RAF intervals, ms. Each cell is the median of 3 runs. No physical FPS.\n')
print('| Engine | Width | Theme | Scene | Median 2 → 3 | p95 2 → 3 | >25 ms 2 → 3 |')
print('|---|---:|---|---|---:|---:|---:|')
for key in sorted(a):
    cols = list(map(str,key))
    for metric in ('median_ms','p95_ms','long_frame_ratio'):
        fmt = '.1%' if metric == 'long_frame_ratio' else '.1f'
        cols.append(' → '.join(format(g[key][metric],fmt) for g in (a,b)))
    print('| '+' | '.join(cols)+' |')
print('\nMedian encoded resource bytes per complete interaction run, excluding HTML\n')
for engine in ('chromium','webkit'):
    for width in (390,1440):
        totals = []
        for report in (before,after):
            rows = [r for r in report['results'] if r['engine']==engine and r['width']==width]
            totals.append(median(sum(i['encodedBodySize'] for i in r['raw']['resources']) for r in rows))
        print('-', engine, width, *totals)
