"""Pure-Python bridge. All searches are executed by the C++ binary."""
import csv
import io
import json
import os
import statistics
import subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BINARY = ROOT/'build'/'filesearch'
DEFAULT = dict(directory='samples/demo_corpus', query='memory', threads=2, schedule='static', operator='CONTAINS', second_query='', recursive=True, extensions=['.txt'], filename='', min_kb=0.0, max_kb=0.0, selected_files='', ignore_case=False, whole_word=False)

def command(settings, *, limit=None, binary=BINARY):
    s={**DEFAULT, **settings}
    args=[str(binary), s['directory'], s['query'], str(s['threads']), '--json', '--schedule', s['schedule'], '--operator', s['operator'], '--extensions', ','.join(s['extensions'])]
    for key, flag in [('recursive','--recursive'),('ignore_case','--ignore-case'),('whole_word','--whole-word')]:
        if s[key]: args.append(flag)
    for key, flag in [('filename','--filename'),('min_kb','--min-kb'),('max_kb','--max-kb')]:
        if s[key]: args.extend([flag,str(s[key])])
    if s['operator'] != 'CONTAINS': args.extend(['--second-query',s['second_query']])
    for file in s['selected_files'].splitlines():
        if file.strip(): args.extend(['--file',file.strip()])
    if limit is not None: args.extend(['--limit',str(limit)])
    return args

def run_search(settings, *, limit=None, binary=BINARY, timeout=120):
    if not Path(binary).is_file(): raise RuntimeError('C++ binary not found. Run bash scripts/build.sh first.')
    try:
        p=subprocess.run(command(settings,limit=limit,binary=binary), cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout, check=False)
    except (OSError,subprocess.TimeoutExpired) as e: raise RuntimeError(f'Cannot run C++ search: {e}') from e
    try: r=json.loads(p.stdout)
    except json.JSONDecodeError as e: raise RuntimeError(f'Invalid C++ JSON (exit {p.returncode}): {p.stderr[:300]}') from e
    if p.returncode != 0 or r.get('errors'):
        raise RuntimeError('; '.join(r.get('errors',[])) or p.stderr or f'Exit {p.returncode}')
    if r.get('version')!='3.0.0': raise RuntimeError('Expected V3.0.0 C++ binary')
    return r

def signature(r):
    return (r['files_discovered'],r['files_scanned'],r['matching_lines'],r['bytes_read'],r['result_digest'])

def benchmark(settings, repeats=5, schedules=('static','dynamic'), threads=(1,2,4,8), progress=None, runner=run_search):
    if not 1<=repeats<=20: raise ValueError('Repeats must be 1-20')
    configs=[(schedule,n) for schedule in schedules for n in threads]
    if not configs or 1 not in threads: raise ValueError('Include a 1-thread baseline')
    ref=signature(runner({**settings,'schedule':'static','threads':1},limit=0))
    times={c:[] for c in configs}; raw=[]; done=0; total=len(configs)*(repeats+1)
    def measure(config,trial):
        nonlocal done
        schedule,n=config
        r=runner({**settings,'schedule':schedule,'threads':n},limit=0)
        if signature(r)!=ref: raise RuntimeError(f'Result mismatch: {schedule}, {n} threads; dataset may have changed')
        if trial:
            times[config].append(r['search_ms']);raw.append(dict(schedule=schedule,threads=n,trial=trial,search_ms=r['search_ms'],scan_ms=r['scan_ms'],total_ms=r['total_ms'],files_scanned=r['files_scanned'],matching_lines=r['matching_lines'],result_digest=r['result_digest']))
        done+=1
        if progress: progress(done,total)
    for c in configs: measure(c,0)
    for trial in range(1,repeats+1):
        # Rotate configuration order to reduce fixed-order bias.
        offset=(trial-1)%len(configs)
        for c in configs[offset:]+configs[:offset]: measure(c,trial)
    rows=[]
    for schedule,n in configs:
        t=times[(schedule,n)]; med=statistics.median(t); base=statistics.median(times[(schedule,1)])
        speed=base/med if med>0 else None
        rows.append(dict(schedule=schedule,threads=n,repeats=repeats,median_ms=med,min_ms=min(t),max_ms=max(t),speedup=speed,efficiency_pct=100*speed/n if speed is not None else None,files_scanned=ref[1],matching_lines=ref[2],status='PASS (digest)'))
    return rows,raw

def csv_bytes(rows, fields=None):
    if fields is None: fields=list(rows[0]) if rows else []
    out=io.StringIO(newline=''); writer=csv.DictWriter(out,fieldnames=fields);writer.writeheader()
    # Protect spreadsheet users against formula injection in untrusted text cells.
    for row in rows:
        safe={k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v) for k,v in row.items() if k in fields}
        writer.writerow(safe)
    return out.getvalue().encode('utf-8-sig')
