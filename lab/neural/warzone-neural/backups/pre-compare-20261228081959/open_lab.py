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
port = 11625
try:
    with urllib.request.urlopen('http://127.0.0.1:11625/status', timeout=2) as response:
        if json.load(response).get('apiVersion',0)<6:
            port = 11629
except (OSError,ValueError,urllib.error.URLError):
    pass
URL = f'http://127.0.0.1:{port}/'


def ready():
    try:
        with urllib.request.urlopen(URL + 'status', timeout=2) as response:
            return json.load(response).get('apiVersion',0)>=6
    except (OSError, ValueError, urllib.error.URLError):
        return False


if not ready():
    subprocess.Popen([sys.executable, str(ROOT / 'dashboard.py'), str(port)], cwd=ROOT,
                     creationflags=subprocess.CREATE_NO_WINDOW,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(20):
        if ready():
            break
        time.sleep(0.5)
    else:
        raise SystemExit(f'The updated Neural Lab could not start on port {port}.')
webbrowser.open(URL)
