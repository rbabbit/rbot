"""Explicit local practice cycle. Consume finished matches once, preserve the parent and test the child."""
from fit import build
from play import play
from verify import verify
from diagnostics import compare
from data import ar,ROOT,save
import sys,re

def practice(source,name,count):
    assert all(re.fullmatch('[A-Za-z0-9_-]+',s) for s in (source,name))
    assert 1<=count<=3
    assert not (ROOT/name).exists()
    records=ar.rows(source)
    assert records and not list((ROOT/source).glob('running-*.json'))
    for row in records:verify(row)
    build(name,source)
    compare(name,source)
    play(name,count)
    results=[verify(r) for r in ar.rows(name)]
    assert len(results)==count
    save(ROOT/name/'results.json',results)

if __name__=='__main__':
    practice(sys.argv[1],sys.argv[2],int(sys.argv[3]))