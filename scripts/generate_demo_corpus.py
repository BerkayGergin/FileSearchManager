#!/usr/bin/env python3
"""Reconstructed synthetic V3 demonstration corpus (not original V2 files)."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'samples'
TOPICS={
'operating_systems':['virtual addressing','process lifecycle','page replacement','file systems','deadlock','interrupts','resource allocation','CPU scheduling'],
'programming':['C++ containers','RAII','exceptions','compilation','unit testing','debugging','function design','data structures'],
'databases':['relational models','indexes','transactions','normal forms','SQL joins','query plans','constraints','backup'],
'networking':['TCP connections','IP addressing','routing tables','DNS resolution','HTTP requests','packet loss','subnets','latency'],
'cybersecurity':['access control','authentication','audit logs','encryption','input validation','software updates','least privilege','integrity checks'],
'project_documents':['project scope','team workflow','acceptance criteria','release checklist','design review','test evidence','version control','user guide']}
# Per-keyword target matching lines, preserving the documented V2 demo counts.
COUNTS={'memory':14,'network':30,'database':26,'error':16,'thread':1}
CONTEXT={'memory':'memory is a finite resource; release allocations when finished.', 'network':'network reliability depends on measured latency and correct configuration.', 'database':'database consistency requires careful transaction design.', 'error':'error handling should provide clear diagnostics.', 'thread':'thread synchronization protects shared results.'}

def put(path,text):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        if path.read_text(encoding='utf-8') != text:
            raise RuntimeError(f'Refusing to replace existing different file: {path}')
    else: path.write_text(text,encoding='utf-8')

def main():
    base={'a.txt':'Introduction\nmemory management\n','b.txt':'shared memory\n','notes.txt':'Project notes\n','zehra_match.txt':'Example\nmemory management\nshared memory\nmemory memory\n','zehra_no_newline.txt':'First line\nmemory management','zehra_empty.txt':'','zehra_no_match.txt':'No matching content\n'}
    for name,text in base.items(): put(ROOT/name,text)
    i=0
    for group,topics in TOPICS.items():
        for topic in topics:
            name=topic.lower().replace(' ','_')
            lines=[topic.title(),f'This synthetic teaching note introduces {topic}.', 'Record assumptions before conducting an experiment.','Use reproducible inputs and document observed behavior.']
            for key,count in COUNTS.items():
                if (i+{'memory':0,'network':7,'database':14,'error':21,'thread':28}[key])%48<count:
                    lines.append(CONTEXT[key])
            lines.append('Review the result and compare with the expected outcome.')
            put(ROOT/'demo_corpus'/group/(name+'.txt'),'\n'.join(lines)+'\n');i+=1
    for name,text in {'empty.txt':'','no_match.txt':'No relevant expression here.\n','uppercase_memory.txt':'MEMORY\n','turkish_notes.txt':'İşletim sistemleri ve dosya yönetimi.\n','no_final_newline.txt':'memory'}.items():put(ROOT/'demo_corpus'/'edge_cases'/name,text)
    print('Created or verified 7 base + 53 demo files.')
if __name__=='__main__':main()
