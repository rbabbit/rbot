from pathlib import Path
import sys
def disable(app, home):
    sys.path.insert(0,str(app))
    from history import History
    h=History(home)
    try:
        h.select('rbot',0)
        assert tuple(h.db.execute('SELECT map,enabled FROM settings WHERE id=1').fetchone())==('rbot',0)
    finally:
        h.db.close()
if __name__=='__main__':
    disable(Path('/opt/opa-3v3'),Path('/var/lib/opa-3v3'))
