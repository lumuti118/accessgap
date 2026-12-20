import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..'))
import sys,unittest; sys.path.insert(0,'..'); sys.path.insert(0,'.')
from gaps import *
S=lambda a,b,t="x":{"start":a,"end":b,"text":t}
class T(unittest.TestCase):
 def test_full(self): self.assertEqual(uncovered([S(0,60)],[S(2,62)]),[]); self.assertEqual(coverage([S(0,60)],[S(2,62)]),1.0)
 def test_missing_middle(self):
  f=uncovered([S(0,120)],[S(0,30),S(80,120)]); self.assertEqual(len(f),1); self.assertGreater(f[0].seconds,30)
 def test_lag_not_flagged(self): self.assertEqual(uncovered([S(0,20)],[S(3,23)]),[])
 def test_short_pause_ignored(self): self.assertEqual(uncovered([S(0,30)],[S(0,12),S(20,30)]),[])
 def test_no_signing_at_all(self): self.assertEqual(len(uncovered([S(0,60)],[])),1); self.assertEqual(coverage([S(0,60)],[]),0.0)
 def test_no_speech(self): self.assertIsNone(coverage([],[S(0,5)]))
 def test_lag(self): self.assertEqual(lag([S(0,5),S(20,25)],[S(3,8),S(24,29)]),3.5)
 def test_bad_segments_dropped(self): self.assertEqual(report([S(5,5),S(0,10)],[S(0,10)])["speech_segments"],1)
 def test_note_present(self): self.assertIn("not a judgement",report([],[])["note"])
if __name__=="__main__": unittest.main()
