"""One feedback match followed by two independent matches with a frozen package."""
import sys,subprocess
from data import ar,ROOT,HERE
def play(label,n):
    dest=ROOT/label
    assert not ar.rows(label) and not list(dest.glob('running-*.json'))
    subprocess.run(['node',str(HERE/'check.cjs'),str(dest/'model.json')],check=True)
    ar.games([(label,label)]*n)
    print(label,ar.summary(label))
if __name__=='__main__':play(sys.argv[1],int(sys.argv[2]))