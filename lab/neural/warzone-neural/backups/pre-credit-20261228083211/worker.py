"""Run successive research-policy matches, checkpointing after each match."""
import subprocess
import sys
import time
from pathlib import Path

def run_loop(root, run=subprocess.run, limit=None, pause=time.sleep, mode="research"):
    if mode not in ("research", "economy", "management", "navigation", "cannon", "external", "combined"):
        raise ValueError("Unknown training mode")
    completed = 0
    while not (root / "stop").exists() and (limit is None or completed < limit):
        result = run([sys.executable, "-u", str(root / ("train_" + mode + ".py"))], cwd=root)
        if result.returncode:
            print("Training stopped after an error. See the log.", flush=True)
            return result.returncode
        completed += 1
        print("Checkpoint saved. Ready for the next match.", flush=True)
        if not (root / "stop").exists() and (limit is None or completed < limit):
            pause(1)
    print("Stopped after the last completed match.", flush=True)
    return 0

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "research"
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    if limit not in (0, 1, 5, 10):
        raise ValueError("Unsupported match limit")
    sys.exit(run_loop(Path(__file__).resolve().parent, limit=limit or None, mode=mode))
