"""Open the current Lab, starting it if it is not already running."""
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URL = 'http://127.0.0.1:11624/'


def ready():
    try:
        with urllib.request.urlopen(URL + 'status', timeout=2) as response:
            return json.load(response).get('apiVersion') == 3
    except (OSError, ValueError, urllib.error.URLError):
        return False


if not ready():
    subprocess.Popen([sys.executable, str(ROOT / 'dashboard.py'), '11624'], cwd=ROOT,
                     creationflags=subprocess.CREATE_NO_WINDOW,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(20):
        if ready():
            break
        time.sleep(0.5)
    else:
        raise SystemExit('The updated Neural Lab could not start on port 11624.')
webbrowser.open(URL)
