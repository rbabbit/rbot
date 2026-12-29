"""Offline tests for the new BFC evaluation and Warzone score contract."""
import json
from pathlib import Path
import tempfile
import unittest
import credit, bfc_train

class NativeScoreTests(unittest.TestCase):
    def test_recycle_does_not_pay_and_terminal_kill_counts(self):
        rows=[dict(frame=dict(extra=[0]*12,units=5,feedback={'casualties':n,'demolished':n,
                      'factoriesLost':n,'escaped':0})) for n in (0,50,50,0,0)]
        counters=dict(kills=13,droidsLost=317,structureKills=0,structuresLost=4)
        credit.rewards(rows,{2:-1,4:1},{2:counters,4:dict(counters,kills=1,droidsLost=0,structuresLost=0)})
        self.assertEqual([rows[i]['reward'] for i in (0,1,3)],[0,0,0])
        self.assertAlmostEqual(rows[2]['reward'],-1.312)
        self.assertAlmostEqual(rows[4]['reward'],1.001)
        credit.rewards(rows,{2:-1,4:1})
        self.assertEqual([r['reward'] for r in rows],[0,0,-1,0,1])
        with self.assertRaises(ValueError):credit.rewards(rows,{4:1},{4:dict(counters,kills=-1)})
    def test_native_crosscheck(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            players=[dict(kills=i,droidsLost=1-i,droidsBuilt=5,droids=4+i,structureKills=0,
                          structuresLost=0,position=i,usertype=['loser','winner'][i]) for i in range(2)]
            result=dict(complete=True,seconds=70,players=players)
            (p/'engine.log').write_text('__REPORTextended__'+json.dumps(dict(gameTime=70001,playerData=players))+'__ENDREPORTextended__')
            self.assertEqual(credit.native_score(p,result)['kills'],0)
            players[0]['kills']=100
            with self.assertRaises(ValueError):credit.native_score(p,result)
    def test_group_breach_requires_persistence(self):
        frames=[]
        for n in (1,1,10,0,10,10,10):
            extra=[0]*12
            extra[4]=n/10
            frames.append(dict(frame=dict(units=10,extra=extra)))
        credit.rewards(frames,{6:-1})
        self.assertEqual([r['reward'] for r in frames],[0,0,0,0,.02,0,-1])
    def test_control_cannot_promote(self):
        rows=[dict(side=side,job=str(i)+side,sha256=side,outcome='loser')
              for side in ('candidate','control') for i in range(8)]
        self.assertFalse(bfc_train.qualifies(rows))
        rows[-1]['outcome']='winner'
        self.assertFalse(bfc_train.qualifies(rows))
        rows[0]['outcome']='winner'
        self.assertFalse(bfc_train.qualifies(rows))
        rows[1]['outcome']='winner'
        self.assertTrue(bfc_train.qualifies(rows))
        self.assertFalse(bfc_train.qualifies(rows[:-1]))
        for r in rows:r['sha256']='same'
        self.assertFalse(bfc_train.qualifies(rows))
