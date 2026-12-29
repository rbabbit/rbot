import ast
import json
import re
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import train_research as shared


class ReplayTests(unittest.TestCase):
    def test_known_gameover_only(self):
        path = Path('C:/llama/install/wz/match.py')
        tree = ast.parse(path.read_text(encoding='utf-8'))
        function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'fatal_error')
        scope = {'re': re}
        exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), 'exec'), scope)
        fatal = scope['fatal_error']
        log = Path('C:/llama/wz-runs/research-f0503ed4312c41bea58780b402beb894/engine.log')
        text = log.read_text(encoding='utf-8', errors='replace')
        assertion = next(line for line in text.splitlines() if 'Assert in Warzone' in line)
        self.assertIsNone(fatal(text))
        self.assertIsNotNone(fatal(assertion))
        self.assertIsNotNone(fatal(text + '\nAssert in Warzone: another assertion'))
        self.assertIsNotNone(fatal(text + '\nTypeError: script failed'))

    def test_requires_completed_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            job = Path(tmp)
            result = SimpleNamespace(returncode=0, stdout=json.dumps({'complete': True}), stderr='')
            with patch.object(shared.subprocess, 'run', return_value=result):
                with self.assertRaises(RuntimeError):
                    shared.run_engine(job)
                (job / 'match.wzrp').write_bytes(b'x' * 101)
                self.assertIs(shared.run_engine(job), result)
                result.returncode = 1
                with self.assertRaises(RuntimeError):
                    shared.run_engine(job)


if __name__ == '__main__':
    unittest.main()
