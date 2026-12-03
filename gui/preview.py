"""Bounded text preview and escaped highlighting; no arbitrary HTML injection."""
import html
import re
from pathlib import Path
from backend import ROOT

def preview_lines(directory, path, target, radius=3, max_line=2000):
    base=(ROOT/directory).resolve();p=(ROOT/path).resolve()
    if not p.is_relative_to(base) or not p.is_file(): raise ValueError('File outside search directory or unavailable')
    lo=max(1,target-radius);hi=target+radius;result=[]
    with p.open(encoding='utf-8',errors='replace') as f:
        for n,line in enumerate(f,1):
            if n>hi: break
            if n>=lo: result.append((n,line.rstrip('\r\n')[:max_line]))
    return result

def highlighted(line, settings):
    terms=[settings['query']]
    if settings.get('operator') in ('AND','OR'): terms.append(settings.get('second_query',''))
    terms=sorted({t for t in terms if t},key=len,reverse=True)
    if not terms: return html.escape(line)
    pattern='|'.join(re.escape(t) for t in terms)
    if settings.get('whole_word'): pattern=r'(?<![A-Za-z0-9_\u0080-\U0010ffff])(?:'+pattern+r')(?![A-Za-z0-9_\u0080-\U0010ffff])'
    flags=re.IGNORECASE|re.ASCII if settings.get('ignore_case') else 0
    last=0;parts=[]
    for m in re.finditer(pattern,line,flags):
        parts.extend([html.escape(line[last:m.start()]),'<mark>'+html.escape(m.group())+'</mark>']);last=m.end()
    return ''.join(parts)+html.escape(line[last:])
