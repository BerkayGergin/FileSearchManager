#!/usr/bin/env python3
"""Run reproducible benchmarks through the same C++ bridge as the GUI."""
import argparse
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'gui'))
from backend import DEFAULT, benchmark, csv_bytes, run_search
DATASETS={'small':('samples/demo_corpus',True,53,15),'large':('benchmark_data',False,100,2000),'uneven':('benchmark_uneven',False,100,10000)}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--dataset',choices=[*DATASETS,'all'],default='all');p.add_argument('--repeats',type=int,default=5);p.add_argument('--output',type=Path,default=ROOT/'benchmark_results');a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True);summary=[];raw=[];workers=[];settings_by_dataset={}
    for name,(directory,recursive,files,matches) in DATASETS.items():
        if a.dataset not in ('all',name):continue
        settings={**DEFAULT,'directory':directory,'recursive':recursive};settings_by_dataset[name]=settings
        ref=run_search({**settings,'threads':1,'schedule':'static'})
        if (ref['files_scanned'],ref['matching_lines'])!=(files,matches):raise RuntimeError(f'{name}: unexpected dataset counts')
        for schedule in ('static','dynamic'):
            for n in (1,2,4,8):
                r=run_search({**settings,'threads':n,'schedule':schedule})
                if r['matches']!=ref['matches']:raise RuntimeError(f'{name}: exact equality failed')
                if sum(w['files_scanned'] for w in r['workers'])!=files or sum(w['match_count'] for w in r['workers'])!=matches or sum(w['bytes_read'] for w in r['workers'])!=r['bytes_read']:raise RuntimeError('Worker total mismatch')
                workers.extend(dict(dataset=name,schedule=schedule,threads=n,**w) for w in r['workers'])
        rows,runs=benchmark(settings,a.repeats)
        summary.extend(dict(dataset=name,**r) for r in rows);raw.extend(dict(dataset=name,**r) for r in runs)
        print(f'\n{name}: {files} files, {matches} matches; exact equality passed for 8 configurations',flush=True)
        for r in rows: print(f"{r['schedule']:7} {r['threads']} thread(s): {r['median_ms']:9.4f} ms | {r['speedup']:.2f}x | {r['status']}",flush=True)
    meta=dict(timestamp_utc=datetime.now(timezone.utc).isoformat(),platform=platform.platform(),machine=platform.machine(),logical_cpu_count=os.cpu_count(),python=platform.python_version(),compiler=subprocess.run(['g++','--version'],capture_output=True,text=True).stdout.splitlines()[0],settings=settings_by_dataset,repeats=a.repeats,measurement='C++ search_ms; excludes scan, sort, digest and output; includes launch, matching, merging and join',baseline='1-thread median of same schedule',note='Synthetic datasets; timings specific to this environment; worker snapshots are separate exact-equality runs.')
    for filename,data in [('performance_summary.csv',summary),('performance_raw.csv',raw),('worker_snapshots.csv',workers)]: (a.output/filename).write_bytes(csv_bytes(data))
    (a.output/'benchmark.json').write_text(json.dumps(dict(metadata=meta,summary=summary,raw=raw,worker_snapshots=workers),indent=2),encoding='utf-8')
    print(f'\n{len(raw)} measured runs; results in {a.output}')
if __name__=='__main__':main()
