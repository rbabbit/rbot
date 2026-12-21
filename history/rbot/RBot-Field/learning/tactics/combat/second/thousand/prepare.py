import sys,hashlib,re
from pathlib import Path
folder=Path(sys.argv[1])
s=Path(sys.argv[2]).read_bytes()
assert b')RB47"' not in s
(folder/'aggressive.js').write_bytes(s)
(folder/'mp_learning.py').write_text(re.sub(r"CHAMP='[a-f0-9]+'","CHAMP='"+hashlib.sha256(s).hexdigest()+"'",Path('../live/mp_learning.py').read_text()))
(Path.home()/'rb47-field/src/src/rbot-controller.inc').write_bytes(b'R"RB47('+s+b')RB47"')
