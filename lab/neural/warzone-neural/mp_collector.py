"""Executed read-only over SSH. Return numeric bot experience only, never names or raw reports."""
from pathlib import Path
import hashlib
import json
import sqlite3
import sys
import re

APP=Path('/opt/opa-3v3')
STATE=Path('/var/lib/opa-3v3')
PROFILES=Path('/var/lib/rblab')

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def episodes(log, games):
    # Each isolated host slot has its own append-only script log.
    if not log.is_file() or log.is_symlink():return
    by_game={}
    with log.open(encoding='utf8',errors='replace') as stream:
        for line in stream:
            if not line.startswith('WZMP1@') or len(line)>4096:continue
            try:
                r=json.loads(line[6:])
                wall=r['at']/1000
                selected=[g for g in games if g['hosted']<=wall<g['closed']+1]
                if len(selected)!=1:continue
                g=selected[0]
                rows=by_game.setdefault(g['id'],[])
                if len(rows)<=550:rows.append(r)
            except (KeyError,ValueError,TypeError,OverflowError):
                continue
    for g in games:
        rows=by_game.get(g['id'],[])
        if not 2<=len(rows)<=550:continue
        if any(r.get('frame',{}).get('seq')!=i for i,r in enumerate(rows,1)):continue
        if rows[0]['at']/1000>g['played']+180 or abs(rows[-1]['at']/1000-g['closed'])>120:continue
        yield dict(game=g['id'],port=g['port'],closed=g['closed'],reward=1 if g['winners']==1 else -1,rows=rows)

def collect(request):
    db=sqlite3.connect('file:'+str(STATE/'lobby.sqlite3')+'?mode=ro',uri=True)
    db.row_factory=sqlite3.Row
    selected=STATE/'bot-version'
    state=dict(selected=selected.read_text().strip() if selected.exists() else '',
               enabled=bool(db.execute('SELECT enabled FROM settings').fetchone()[0]),
               rooms=[r['phase'] for r in json.loads((STATE/'status.json').read_text())['rooms'].values()],
               versions={},games=[],unmatched=0)
    state['spaceMB']=__import__('shutil').disk_usage(PROFILES).free//(1024**2)
    state['results']={}
    for row in db.execute("""SELECT COALESCE(b.version,'') AS version,
            SUM(r.winners=1) AS wins,SUM(r.winners=2) AS losses
            FROM games g JOIN rosters r ON g.id=r.game LEFT JOIN bot_versions b ON b.game=g.id
            WHERE g.map='rbot' AND g.result='Finished' AND g.closed IS NOT NULL AND r.winners IN (1,2)
            GROUP BY b.version"""):
        state['results'][row['version']]={'wins':row['wins'],'losses':row['losses']}
    state['live']=[]
    state['skipped']=[]
    for key,info in request.items():
        if not re.fullmatch('[a-f0-9]{32}',key):raise ValueError('Invalid version')
        directory=APP/'bot-versions'/key
        if not directory.is_dir():continue
        m=json.loads((directory/'manifest.json').read_text())
        if (m['id']!=key or digest(directory/'bot.wz')!=info['bot'] or
            digest(directory/'policy.zip')!=info['policy'] or digest(directory/'rbot3.js')!=info['script']):
            raise ValueError('Remote version files differ for '+key)
        state['versions'][key]=m['name']
        if not info['collect']:continue
        for g in db.execute("""SELECT g.id,g.hosted,g.port FROM games g JOIN bot_versions b ON b.game=g.id
                WHERE b.version=? AND g.played IS NOT NULL AND g.closed IS NULL""",(key,)):
            trace=PROFILES/str(g['port'])/'versions'/key/'logs/rbot3.0.log'
            info_live=dict(game=g['id'],port=g['port'],decisions=0)
            if trace.is_file() and not trace.is_symlink():
                with trace.open('rb') as stream:
                    stream.seek(max(0,trace.stat().st_size-8192))
                    for line in stream:
                        if not line.startswith(b'WZMP1@'):continue
                        try:
                            row=json.loads(line[6:])
                            if row['at']/1000>=g['hosted']:
                                info_live.update(decisions=int(row['frame']['seq']),seconds=int(row['frame']['time'])//1000)
                        except (ValueError,TypeError,KeyError):continue
            state['live'].append(info_live)
        query="""SELECT g.id,g.port,g.hosted,g.played,g.closed,r.winners FROM games g
               JOIN bot_versions v ON v.game=g.id JOIN rosters r ON r.game=g.id
               WHERE v.version=? AND g.map='rbot' AND g.result='Finished' AND g.closed IS NOT NULL
               AND g.played IS NOT NULL AND r.winners IN (1,2) ORDER BY g.id"""
        games=[g for g in db.execute(query,(key,)) if g['id'] not in info['known']]
        matched=0
        for port in (2181,2182):
            log=PROFILES/str(port)/'versions'/key/'logs/rbot3.0.log'
            for episode in episodes(log,[g for g in games if g['port']==port]):
                if not any(r.get('accepted') for r in episode['rows']):
                    state['skipped'].append(dict(version=key,game=episode['game'],closed=episode['closed'],
                        reward=episode['reward'],decisions=len(episode['rows']),reason='No accepted movement orders'))
                    matched+=1
                    continue
                if len(state['games'])>=24:break
                state['games'].append(dict(version=key,**episode))
                matched+=1
        state['unmatched']+=max(0,len(games)-matched)
    db.close()
    return state

if __name__=='__main__':
    print(json.dumps(collect(json.loads(sys.argv[1])),separators=(',',':'),allow_nan=False))
