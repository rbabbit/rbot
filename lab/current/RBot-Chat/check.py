from pathlib import Path
import tempfile,json,hashlib,base64,concurrent.futures
import banter as b
with tempfile.TemporaryDirectory() as d:
 h=Path(d)
 b.DB=h/'banter.db'
 script=h/'multiplay/skirmish/rbot3.js';script.parent.mkdir(parents=True)
 code=Path('controller.js').read_bytes()
 pk=bytes(range(32));raw=base64.b64encode(pk).decode();key=hashlib.sha256(pk).hexdigest()
 def host():
  script.write_bytes(code)
  v=b.Session(h)
  v.feed('WZEVENT: player join: 13 '+raw+' '+key+' test test')
  assert v.key is None
  v.feed('WZEVENT: player join: 1 '+raw+' '+key+' test test')
  assert v.key==key
  return v
 a=host()
 a.feed('WZEVENT: startMultiplayerGame')
 a.feed('RBSAID 01')
 a.feed('RBSAID 01')
 def end(v,who):
  players=[dict(index=i,usertype='winner' if i==0 else 'loser',publicKey=raw) for i in [0,1]]
  v.feed(who+'__REPORTextended__'+json.dumps(dict(game=dict(maxPlayers=2,timeout=False),playerData=players))+'__ENDREPORTextended__')
 end(a,'')
 assert b.records()[key]=='W01'
 a=b.Session();a.feed('RBCHATID '+key);a.feed('info    |00:00:00: [loadMultiScripts:589] RBot loaded in multiplayer slot 1')
 a.feed('RBSAID 1b');end(a,'RBEND ')
 assert b.records()[key]=='L011b'
 a=host()
 assert b'"L011b"' in script.read_bytes()
 a.feed('WZEVENT: playerLeft: 1 1')
 assert a.key is None
 with concurrent.futures.ThreadPoolExecutor(2) as ex:list(ex.map(lambda i:b.save(key,msg=format(i,'02x')),range(60)))
 assert len(b.records()[key])==61
 b.DB.write_text(''.join(f'{x:064x} W'+'01'*30+'\n' for x in range(18000)))
 size=b.DB.stat().st_size
 b.save(key,msg='98')
 assert len(b.records())==18000 and key in b.records() and '0'*64 not in b.records() and size*2<5000000
 print('PASS join/host handover, spectators, outcomes, deduplication, history, eviction. Max two files',size*2)
