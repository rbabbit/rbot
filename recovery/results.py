from pathlib import Path as P
import csv,collections
base=P(__file__).resolve().parents[1]/'lab/current/RBot-Plasma/extreme/camp91/coin/repair/versus/revised'
total=0
for opponent in ('camp','rox'):
    with (base/opponent/'scores.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==25 and {int(r['index']) for r in rows}==set(range(25))
    scores=collections.Counter(r['result'] for r in rows)
    print(opponent,scores)
    total+=scores['winner']
assert total==49
