"""Prune only engine diagnostics in an idle slot's private logs directory."""
import re
import time

LOG = re.compile(r'WZlog-\d{4,8}_\d{6}\.txt|netplay-\d{8}_\d{6}\.log|init\.\d+\.log|(?:game[-_]?log|stats)[-_][\d_-]+\.(?:json|log|txt)',re.I)


def prune(slot):
    folder = slot / 'logs'
    cutoff = time.time()-7*86400
    try:
        if slot.is_symlink() or folder.is_symlink() or not folder.is_dir():
            return
        for item in folder.iterdir():
            if LOG.fullmatch(item.name) and not item.is_symlink() and item.is_file():
                if item.stat().st_mtime < cutoff:
                    item.unlink()
    except OSError as error:
        print('Log maintenance failed',error.errno)
