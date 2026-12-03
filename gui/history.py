import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from backend import ROOT
HISTORY=ROOT/'.local'/'history.json'

def load(path=HISTORY):
    if not path.exists(): return []
    with path.open(encoding='utf-8') as f: data=json.load(f)
    if not isinstance(data,list) or not all(isinstance(x,dict) and isinstance(x.get('settings'),dict) for x in data): raise ValueError('Invalid history file')
    return data

def save(entries,path=HISTORY):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=None
    try:
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
            tmp=Path(f.name);json.dump(entries[:100],f,ensure_ascii=False,indent=2)
        os.replace(tmp,path)
    finally:
        if tmp is not None and tmp.exists(): tmp.unlink()

def append(settings,result,path=HISTORY):
    entries=load(path)
    entry=dict(at=datetime.now(timezone.utc).isoformat(timespec='seconds'),settings=settings.copy(),files_scanned=result['files_scanned'],matching_lines=result['matching_lines'],search_ms=result['search_ms'])
    save([entry,*entries],path)
