"""Regression tests for the separate live agent and the standalone export."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
import zipfile
import torch
import numpy as np
import train_external as agent
import lab_status
from unittest.mock import patch

def check_agreement(model,code,frames):
    js='const neuralLayers = '+code.split('const neuralLayers = ',1)[1].split('function labTick(){')[0]
    js+='\nconsole.log(JSON.stringify('+json.dumps(frames)+'.map(frozenCommand)));'
    actual=json.loads(subprocess.run(['node'],input=js,text=True,check=True,capture_output=True).stdout)
    actions=model.predict(np.stack([agent.observe(f) for f in frames]),deterministic=True)[0]
    expected=[agent.command(f,a.tolist()) for f,a in zip(frames,actions)]
    if actual!=expected: raise AssertionError('Frozen snapshot disagrees with the actor')
    return len(expected)

class ExternalTests(unittest.TestCase):
    def test_command(self):
        f=dict(width=37,home=[16,16],goal=[16,134],time=202,seq=1)
        self.assertEqual(agent.command(f,[4,6,0,0,0,0])['target'],[32,134])
        for bad in ([],[1,7,0,0,0,0],[1,6,True,0,0,0]):
            with self.assertRaises(ValueError):agent.command(f,bad)

    def test_no_competing_controller(self):
        source=agent.adapter()
        self.assertNotIn('rbAdvance',source)
        self.assertIn('includeJSON("decision.json"',source)
        self.assertIn('reply.seq===labSeq',source)
        self.assertIn('gameTime-labSent<=5000',source)

    def test_reject_incomplete(self):
        with tempfile.TemporaryDirectory() as tmp:
            job=Path(tmp)
            (job/'engine.log').write_text('LAB_TIMEOUT@1\n')
            (job/'controller.jsonl').write_text('{}\n')
            (job/'outcome.json').write_text('{}')
            with self.assertRaisesRegex(ValueError,'Incomplete bridge'):agent.trace(job)
            with self.assertRaises(FileNotFoundError):agent.load_model(job/'before.zip')

    def test_live(self):
        with tempfile.TemporaryDirectory() as tmp:
            job=Path(tmp)/('external-'+'0'*32)
            job.mkdir()
            (job/'engine.log').write_text('LAB_OBS@{"power":97}\nLAB_ACK@{"seq":52,"time":510402,"accepted":43}\n')
            with patch.object(lab_status,'RUNS',job.parent.resolve()):
                s=lab_status.live('external',True)
                self.assertEqual((s['seconds'],s['recent_samples'],s['last']['power']),(510,52,97))

    def test_snapshot(self):
        torch.set_num_threads(1)
        model=agent.load_model()
        f=dict.fromkeys('power queued units capacity health cyborgs factories camps labs idle buildings trucks deaths x y advance spread moving enemies ex ey visibleBuildings'.split(),0)
        frames=[dict(f,width=37,height=150,home=[16,16],goal=[16,134],time=i*10000+202,seq=i+1,
                     player=0,gates=[i,0],units=i*3,capacity=150) for i in range(30)]
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'test.wz'
            agent.make_controller(model,path)
            with zipfile.ZipFile(path) as z: code=z.read(agent.CONTROLLER).decode()
            self.assertNotIn('decision.json',code)
            self.assertEqual(check_agreement(model,code,frames),30)
