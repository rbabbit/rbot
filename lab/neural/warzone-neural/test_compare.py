"""Local queue and scoring checks. No Warzone processes or VPS access."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import compare

class ComparisonTests(unittest.TestCase):
    def test_plan_and_replays(self):
        entries={'base':{'id':'base'}, 'copy':{'id':'copy'}}
        with tempfile.TemporaryDirectory() as tmp, patch.object(compare,'REPORTS',Path(tmp)), \
                patch.object(compare,'worker',None), patch.object(compare,'latest',None), \
                patch.object(compare,'available',return_value=(entries,{'copy':'base'})), \
                patch.object(compare,'recordings',return_value={'copy':{'games':[42]}}), \
                patch.object(compare.threading,'Thread') as thread:
            for args in [('base','All',1),('copy','invalid',1),('copy','All',True),('copy','All',0)]:
                with self.assertRaises(ValueError):compare.schedule(*args)
            compare.schedule('copy','All',2)
            thread.return_value.start.assert_called_once()
            with self.assertRaises(RuntimeError):compare.schedule('copy','All',1)
            report=compare.status()['current']
            trials=report['trials']
            self.assertEqual([v['id'] for v in report['versions']],['base','copy'])
            self.assertEqual([t['side'] for t in trials],[0,1]*6)
            self.assertEqual([t['opponent'] for t in trials[::2]],list(compare.RIVALS)*2)
            self.assertEqual(len({t['job'] for t in trials}),12)
            self.assertFalse(compare.replay_allowed(trials[0]['job']))
            trials[0]['state']='finished'
            compare.write(compare.latest,report)
            self.assertTrue(compare.replay_allowed(trials[0]['job']))
            self.assertFalse(compare.replay_allowed('../other'))
            self.assertIsNone(compare.previous('../other'))
            thread.return_value.is_alive.return_value=False
            self.assertEqual(compare.status()['current']['state'],'interrupted')

    def test_same_state_scoring(self):
        import train_combined as agent
        import torch
        def actor(a,b):
            probs=[torch.tensor([[.8,.2],[p,1-p]]) for p in [a,b]]
            def dist(inputs):
                return SimpleNamespace(distribution=[SimpleNamespace(probs=p) for p in probs])
            return SimpleNamespace(policy=SimpleNamespace(get_distribution=dist))
        with patch.object(agent,'observe',return_value=[0.0]),patch.object(agent,'NAMES',('lane','objective')):
            result=compare.compare_states([actor(.6,.7),actor(.55,.6)],[{},{}])
            self.assertEqual(result['changed'],0)
            self.assertAlmostEqual(result['shifts']['objective'],.1)
            result=compare.compare_states([actor(.6,.7),actor(.4,.3)],[{},{}])
            self.assertEqual(result['changed'],1)
            self.assertEqual(result['heads'],{'lane':1,'objective':1})
            self.assertEqual(result['states'],2)
