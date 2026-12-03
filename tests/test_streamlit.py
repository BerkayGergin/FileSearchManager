"""Browserless Streamlit AppTest; requires requirements.txt installed."""
from pathlib import Path
import unittest
from streamlit.testing.v1 import AppTest
ROOT=Path(__file__).resolve().parents[1]
class UI(unittest.TestCase):
    def test_search(self):
        at=AppTest.from_file(str(ROOT/'gui'/'app.py'),default_timeout=60).run()
        self.assertFalse(at.exception)
        next(b for b in at.button if b.label=='Run search').click().run(timeout=60)
        self.assertFalse(at.exception)
        self.assertTrue(any(m.label=='Matching lines' and str(m.value)=='15' for m in at.metric))
if __name__=='__main__':unittest.main(verbosity=2)
