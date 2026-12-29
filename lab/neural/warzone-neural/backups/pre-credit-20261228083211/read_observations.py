"""Extract observation records from Warzone logs or stdin."""
import argparse
import json
import sys
from pathlib import Path

FIELDS = ("time", "player", "power", "queuedPower", "units", "structures",
          "labs", "idleLabs", "factories", "idleFactories")

def extract(lines):
    for line in lines:
        if "NEURAL_OBS@" not in line:
            continue
        raw = line.split("NEURAL_OBS@", 1)[1].strip()
        try:
            obj, _ = json.JSONDecoder().raw_decode(raw)
            if obj.get("version") == 1 and all(isinstance(obj.get(k), (int, float)) for k in FIELDS):
                yield obj
        except (ValueError, TypeError):
            continue

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("log", nargs="?", type=Path)
    args = parser.parse_args()
    if args.log:
        with args.log.open(encoding="utf-8", errors="replace") as stream:
            for record in extract(stream):
                print(json.dumps(record))
    else:
        for record in extract(sys.stdin):
            print(json.dumps(record))
