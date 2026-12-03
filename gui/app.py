"""FileSearchManager V3 — Streamlit front end for the C++ CLI."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import html
import json
import pandas as pd
import streamlit as st
from backend import ROOT, DEFAULT, BINARY, run_search, benchmark, csv_bytes
from history import load, save, append
from preview import preview_lines, highlighted

st.set_page_config(page_title='FileSearchManager V3',page_icon='🔎',layout='wide')
st.title('FileSearchManager V3')
st.caption('C++17 · Parallel text search · Static / Dynamic scheduling')
if not BINARY.exists(): st.error('C++ motoru bulunamadı. Terminalde bash scripts/build.sh çalıştırın.');st.stop()
for k,v in DEFAULT.items():
    if k not in st.session_state: st.session_state[k]=v
presets={'Small — 53 documents':('samples/demo_corpus',True),'Large — 200,000 lines':('benchmark_data',False),'Uneven — 1,000,000 lines':('benchmark_uneven',False)}
def apply_preset():
    p=st.session_state.preset
    if p in presets:
        directory,recursive=presets[p]
        for k,v in dict(directory=directory,recursive=recursive,query='memory',operator='CONTAINS',second_query='',extensions=['.txt'],filename='',min_kb=0.0,max_kb=0.0,selected_files='',ignore_case=False,whole_word=False).items(): st.session_state[k]=v

def restore(settings):
    for k,v in DEFAULT.items(): st.session_state[k]=settings.get(k,v)
    st.session_state.preset='Custom'

with st.sidebar:
    st.header('Search configuration')
    st.selectbox('Demo dataset',['Custom',*presets],key='preset',on_change=apply_preset)
    st.text_input('Folder path (WSL/Linux)',key='directory')
    st.text_input('Search term A',key='query')
    st.selectbox('Operator',['CONTAINS','AND','OR','NOT'],key='operator',help='NOT = A exists and B does not exist on the same line.')
    st.text_input('Search term B',key='second_query',disabled=st.session_state.operator=='CONTAINS')
    st.slider('Worker threads',1,8,key='threads')
    st.radio('Scheduling',['static','dynamic'],key='schedule',horizontal=True)
    st.checkbox('Recursive search',key='recursive')
    st.checkbox('Ignore ASCII case',key='ignore_case')
    st.checkbox('Whole word',key='whole_word')
    with st.expander('File filters',expanded=False):
        st.multiselect('Extensions',['.txt','.csv','.md','.log','.json'],key='extensions')
        st.text_input('Filename contains',key='filename')
        st.number_input('Minimum size (KiB)',min_value=0.0,key='min_kb')
        st.number_input('Maximum size (KiB; 0 = unlimited)',min_value=0.0,key='max_kb')
        st.text_area('Selected relative paths (one per line; blank = all)',key='selected_files')
    st.caption('Only regular text files; symbolic links are skipped. ASCII case folding, not Unicode case folding.')
settings={k:st.session_state[k] for k in DEFAULT}

def current_result():
    return st.session_state.get('last_result')

def worker_view(r,key):
    workers=r['workers']
    if not workers: st.info('No worker statistics.');return
    df=pd.DataFrame(workers).rename(columns={'worker_id':'Worker','files_scanned':'Files','match_count':'Matches','elapsed_ms':'Elapsed (ms)','bytes_read':'Bytes'})
    st.dataframe(df,hide_index=True,use_container_width=True)
    st.bar_chart(df.set_index('Worker')[['Bytes']])
    st.bar_chart(df.set_index('Worker')[['Elapsed (ms)']])
    st.caption('Worker elapsed time includes search and result merging; it is not CPU utilization or live monitoring.')
    st.download_button('Download thread activity CSV',csv_bytes(workers),'thread_activity.csv','text/csv',key=key)

search_tab,perf_tab,worker_tab,history_tab=st.tabs(['Search','Performance analysis','Thread activity','History'])
with search_tab:
    st.subheader('Search files')
    st.caption('Results are collected in C++ and sorted by path and line. The UI displays a bounded preview; full export is available on request.')
    display_limit=st.selectbox('Result preview limit',[100,500,2000,10000],index=1)
    if st.button('Run search',type='primary'):
        st.session_state.pop('last_result',None);st.session_state.pop('full_export',None)
        try:
            with st.spinner('Searching with C++…'): r=run_search(settings,limit=display_limit)
            st.session_state.last_result=r;st.session_state.last_settings=settings.copy()
            try: append(settings,r)
            except (OSError,ValueError) as exc: st.warning(f'Search succeeded; history not saved: {exc}')
        except RuntimeError as exc: st.error(str(exc))
    r=current_result()
    if r is not None:
        s=st.session_state.last_settings
        st.caption(f"Last search: {s['query']} · {s['directory']} · {s['threads']} workers · {s['schedule']}")
        cols=st.columns(5)
        for col,(label,value) in zip(cols,[('Files scanned',r['files_scanned']),('Matching lines',r['matching_lines']),('Scan',f"{r['scan_ms']:.3f} ms"),('Search',f"{r['search_ms']:.3f} ms"),('Total',f"{r['total_ms']:.3f} ms")]): col.metric(label,value)
        if r['truncated']: st.info(f"Showing {r['returned_matches']:,} of {r['matching_lines']:,} sorted matches.")
        matches=r['matches'];fields=['file_path','line_number','line_text']
        if matches:
            page_size=50;pages=(len(matches)+page_size-1)//page_size
            page=st.number_input('Page',min_value=1,max_value=pages,value=1,key=f"page_{r['result_digest']}_{len(matches)}")
            st.dataframe(pd.DataFrame(matches[(page-1)*page_size:page*page_size]),hide_index=True,use_container_width=True)
            with st.expander('Preview a matching file'):
                selected=st.selectbox('Matching line',range(len(matches)),format_func=lambda i:f"{matches[i]['file_path']}:{matches[i]['line_number']}",key=f"preview_{r['result_digest']}_{len(matches)}")
                m=matches[selected]
                try:
                    lines=preview_lines(s['directory'],m['file_path'],m['line_number']);st.caption('Current file content; may differ if the file changed after search.')
                    for n,line in lines:
                        st.markdown(f'<div style="font-family:monospace;white-space:pre-wrap;overflow-wrap:anywhere;">{n:>5} {highlighted(line,s)}</div>',unsafe_allow_html=True)
                except (OSError,ValueError) as exc: st.warning(str(exc))
        else: st.info('No matching lines.')
        a,b,c=st.columns(3)
        a.download_button('Download shown results',csv_bytes(matches,fields),'shown_results.csv','text/csv')
        b.download_button('Download shown JSON',json.dumps(r,ensure_ascii=False,indent=2),'search_results.json','application/json')
        if c.button('Prepare full CSV'):
            try:
                full=run_search(s)
                if full['result_digest']!=r['result_digest']: raise RuntimeError('Files changed since the search; run the search again.')
                st.session_state.full_export=csv_bytes(full['matches'],fields)
            except RuntimeError as exc: st.error(str(exc))
        if 'full_export' in st.session_state: st.download_button('Download full results CSV',st.session_state.full_export,'search_results.csv','text/csv')
with perf_tab:
    st.subheader('Performance analysis')
    st.write('Same folder, query and filters for each run. Search time is measured in C++; process startup, scanning, sorting, JSON and UI rendering are excluded.')
    repeats=st.slider('Measured repetitions per configuration',3,10,5)
    schedules=st.multiselect('Scheduling methods',['static','dynamic'],default=['static','dynamic'])
    threads=st.multiselect('Thread counts',[1,2,4,8],default=[1,2,4,8])
    if st.button('Run benchmark',type='primary'):
        st.session_state.pop('benchmark_data',None)
        if not schedules or 1 not in threads: st.error('Choose a schedule and include 1 thread as the baseline.')
        else:
            bar=st.progress(0.0,text='Warming up and measuring…')
            try:
                rows,raw=benchmark(settings,repeats,tuple(schedules),tuple(sorted(threads)),lambda d,t:bar.progress(d/t,text=f'{d}/{t} runs'))
                st.session_state.benchmark_data=(rows,raw,settings.copy());bar.empty()
            except (RuntimeError,ValueError) as exc: bar.empty();st.error(str(exc))
    if 'benchmark_data' in st.session_state:
        rows,raw,s=st.session_state.benchmark_data;df=pd.DataFrame(rows)
        st.caption(f"Dataset: {s['directory']} | Query: {s['query']} | Median of repeated measurements | PASS = counts + full-result digest match")
        best=min(rows,key=lambda x:x['median_ms']);st.metric('Fastest measured configuration',f"{best['schedule']} · {best['threads']} threads",f"{best['median_ms']:.3f} ms",delta_color='off')
        st.dataframe(df,hide_index=True,use_container_width=True)
        st.line_chart(df.pivot(index='threads',columns='schedule',values='median_ms'))
        st.line_chart(df.pivot(index='threads',columns='schedule',values='speedup'))
        st.caption('Speedup uses the 1-thread baseline of the same scheduling method. Dynamic scheduling is not guaranteed to be faster.')
        st.download_button('Download benchmark summary CSV',csv_bytes(rows),'performance_report.csv','text/csv')
        st.download_button('Download all measured runs CSV',csv_bytes(raw),'performance_raw.csv','text/csv')
        st.download_button('Download settings and measurements JSON',json.dumps(dict(settings=s,summary=rows,raw=raw),ensure_ascii=False,indent=2),'performance_report.json','application/json')
with worker_tab:
    st.subheader('Worker activity — completed search')
    if current_result() is None: st.info('Run a search first.')
    else: worker_view(current_result(),'worker_download')
with history_tab:
    st.subheader('Search history')
    st.caption('Local only: last 100 searches, no full document contents. Shared app sessions use the same local history file.')
    try:
        entries=load()
        if entries:
            st.dataframe(pd.DataFrame([dict(time=e['at'],query=e['settings']['query'],folder=e['settings']['directory'],threads=e['settings']['threads'],schedule=e['settings']['schedule'],matches=e['matching_lines'],search_ms=e['search_ms']) for e in entries]),hide_index=True,use_container_width=True)
            index=st.selectbox('Restore or delete entry',range(len(entries)),format_func=lambda i:f"{entries[i]['at']} — {entries[i]['settings']['query']}")
            st.button('Restore search settings',on_click=restore,args=(entries[index]['settings'],))
            if st.button('Delete selected entry'): save([e for i,e in enumerate(entries) if i!=index]);st.rerun()
            if st.checkbox('Confirm clear all history') and st.button('Clear history'): save([]);st.rerun()
        else: st.info('No saved searches.')
    except (OSError,ValueError,KeyError,TypeError) as exc: st.error(f'History could not be read: {exc}')
