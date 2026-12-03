import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'gui'))
from backend import command, benchmark, csv_bytes, DEFAULT
from history import save, load, append
from preview import highlighted, preview_lines
class Helpers(unittest.TestCase):
    def test_command(self):
        c=command(dict(query='a; b',operator='NOT',second_query='c',selected_files='a.txt\nsub/b.txt'),limit=0);self.assertIn('a; b',c);self.assertEqual(c.count('--file'),2);self.assertEqual(c[-2:],['--limit','0'])
    def test_benchmark(self):
        def runner(s,limit):return dict(files_discovered=2,files_scanned=2,matching_lines=3,bytes_read=123,result_digest='123',search_ms=8/s['threads'],scan_ms=1,total_ms=10)
        rows,raw=benchmark(DEFAULT,3,runner=runner);self.assertEqual(len(raw),24);self.assertEqual(len(rows),8);self.assertEqual(rows[-1]['speedup'],8);self.assertEqual(rows[-1]['efficiency_pct'],100)
    def test_benchmark_mismatch(self):
        def runner(s,limit):return dict(files_discovered=2,files_scanned=2,matching_lines=3,bytes_read=123,result_digest=str(s['threads']),search_ms=1,scan_ms=1,total_ms=2)
        with self.assertRaises(RuntimeError):benchmark(DEFAULT,runner=runner)
    def test_csv(self): self.assertIn("'=cmd",csv_bytes([{'text':'=cmd'}]).decode('utf-8-sig'))
    def test_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'history.json';self.assertEqual(load(p),[]);append(DEFAULT,dict(files_scanned=2,matching_lines=3,search_ms=1),p);self.assertEqual(load(p)[0]['settings'],DEFAULT);save([],p);self.assertEqual(load(p),[])
    def test_highlight(self):self.assertEqual(highlighted('<b>memory</b>',DEFAULT),'&lt;b&gt;<mark>memory</mark>&lt;/b&gt;')
    def test_whole(self):self.assertEqual(highlighted('memoryx memory',{**DEFAULT,'whole_word':True}),'memoryx <mark>memory</mark>')
    def test_preview(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);p=root/'a.txt';p.write_text('a\nb\nc\n');self.assertEqual(preview_lines(str(root),str(p),2,0),[(2,'b')]);
            with self.assertRaises(ValueError):preview_lines(str(root),'/etc/passwd',1)
if __name__=='__main__':unittest.main(verbosity=2)
