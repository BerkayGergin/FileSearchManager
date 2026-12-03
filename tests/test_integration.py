import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
BIN=Path(sys.argv.pop(1)).resolve()
class Integration(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);(self.root/'sub').mkdir()
        (self.root/'a.txt').write_bytes(b'memory thread\r\nMemory\nmemory memory\nvirtual memory\nnetwork\n"quote" \\ tab\t memory\ninvalid \xff memory')
        (self.root/'empty.txt').touch();(self.root/'sub'/'b.txt').write_text('memory\n',encoding='utf-8');(self.root/'x.log').write_text('memory\n',encoding='utf-8')
    def tearDown(self): self.temp.cleanup()
    def run_cli(self,*args,query='memory',threads=2,code=0,root=None):
        p=subprocess.run([str(BIN),str(root or self.root),query,str(threads),'--json',*args],capture_output=True,text=True,encoding='utf-8',timeout=10);self.assertEqual(p.returncode,code,p.stdout+p.stderr);return json.loads(p.stdout)
    def test_default(self): r=self.run_cli();self.assertEqual((r['files_scanned'],r['matching_lines']),(2,5));self.assertIn('\ufffd',r['matches'][-1]['line_text'])
    def test_recursive(self): self.assertEqual(self.run_cli('--recursive')['matching_lines'],6)
    def test_extensions(self): self.assertEqual(self.run_cli('--extensions','.log')['matching_lines'],1)
    def test_filename(self): self.assertEqual(self.run_cli('--filename','empty')['matching_lines'],0)
    def test_selected(self): self.assertEqual(self.run_cli('--recursive','--file','sub/b.txt')['matching_lines'],1)
    def test_selected_escape(self): self.assertTrue(self.run_cli('--file','../a.txt',code=2)['errors'])
    def test_size(self): self.assertEqual(self.run_cli('--min-kb','1')['files_scanned'],0)
    def test_ignore_case(self): self.assertEqual(self.run_cli('--ignore-case')['matching_lines'],6)
    def test_and(self): self.assertEqual(self.run_cli('--operator','AND','--second-query','thread')['matching_lines'],1)
    def test_or(self): self.assertEqual(self.run_cli('--operator','OR','--second-query','network')['matching_lines'],6)
    def test_not(self): self.assertEqual(self.run_cli('--operator','NOT','--second-query','virtual')['matching_lines'],4)
    def test_blank_query(self): self.assertTrue(self.run_cli(query=' ',code=1)['errors'])
    def test_missing_second(self): self.assertTrue(self.run_cli('--operator','AND',code=1)['errors'])
    def test_invalid_thread(self):
        for n in (0,9,'2x'): self.assertTrue(self.run_cli(threads=n,code=1)['errors'])
    def test_invalid_root(self): self.assertTrue(self.run_cli(root=self.root/'missing',code=1)['errors'])
    def test_invalid_schedule(self): self.assertTrue(self.run_cli('--schedule','wrong',code=1)['errors'])
    def test_invalid_sizes(self): self.assertTrue(self.run_cli('--min-kb','2','--max-kb','1',code=1)['errors'])
    def test_zero_results(self): self.assertEqual(self.run_cli(query='nothing')['matching_lines'],0)
    def test_limit_digest(self):
        a=self.run_cli();b=self.run_cli('--limit','1');c=self.run_cli('--quiet');self.assertEqual(a['result_digest'],b['result_digest']);self.assertEqual(a['result_digest'],c['result_digest']);self.assertTrue(b['truncated']);self.assertEqual(c['matches'],[])
    def test_equal_full_results(self):
        ref=self.run_cli('--recursive',threads=1)
        for s in ('static','dynamic'):
            for n in (1,2,4,8):
                r=self.run_cli('--recursive','--schedule',s,threads=n);self.assertEqual(r['matches'],ref['matches']);self.assertEqual(r['result_digest'],ref['result_digest']);self.assertEqual(sum(w['files_scanned'] for w in r['workers']),r['files_scanned']);self.assertEqual(sum(w['match_count'] for w in r['workers']),r['matching_lines'])
    def test_symlink(self):
        (self.root/'link.txt').symlink_to(self.root/'a.txt');self.assertEqual(self.run_cli()['files_scanned'],2)
if __name__=='__main__':unittest.main(verbosity=2)
