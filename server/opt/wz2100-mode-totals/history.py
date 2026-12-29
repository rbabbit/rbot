"""Anonymous projection. Store opaque per-report references separately from private game IDs."""
from contextlib import closing
from datetime import date
from pathlib import Path
from urllib.parse import parse_qs
import json, re, sqlite3
from wz2100_public_battles import InvalidBattleQuery, PUBLIC_ID
from wz2100_schema3 import public_capture

MAPS = json.loads(Path(__file__).with_name("public_map_names.json").read_text(encoding="utf8"))

def prepare(db):
    # Keep the old completed-battle API unchanged, even on downgrade.
    db.execute("""CREATE TABLE IF NOT EXISTS exit_tokens (
        source TEXT, game TEXT, token TEXT UNIQUE NOT NULL, PRIMARY KEY(source,game)) WITHOUT ROWID""")
    for table,key in (("match_reports","session_id"),("v3_games","game_id")):
        db.execute(f"""INSERT OR IGNORE INTO exit_tokens
            SELECT '{table}', {key}, lower(hex(randomblob(16))) FROM {table}
            WHERE ended_at IS NOT NULL AND result='left'""")
        for op in ("INSERT","UPDATE"):
            db.execute(f"""CREATE TRIGGER IF NOT EXISTS history_{table}_{op} AFTER {op} ON {table}
                WHEN NEW.result='left' AND NEW.ended_at IS NOT NULL BEGIN
                INSERT OR IGNORE INTO exit_tokens VALUES ('{table}',NEW.{key},lower(hex(randomblob(16)))); END""")
        db.execute(f"""CREATE TRIGGER IF NOT EXISTS history_{table}_delete AFTER DELETE ON {table}
                BEGIN DELETE FROM exit_tokens WHERE source='{table}' AND game=OLD.{key}; END""")

UNION = """SELECT COALESCE(m.public_id,t.token) AS id,mode,map,difficulty,ended_at,result,seconds,
    engine_seconds,resumed,participants,map_hash,level,interrupted,partial,missions
    FROM match_reports m LEFT JOIN reporting_extra USING(session_id)
    LEFT JOIN exit_tokens t ON t.source='match_reports' AND t.game=m.session_id
    WHERE ended_at IS NOT NULL
    UNION ALL SELECT COALESCE(v.public_id,t.token),mode,map,difficulty,ended_at,result,seconds,
    engine_seconds,0,participants,NULL,NULL,NULL,NULL,NULL
    FROM v3_games v LEFT JOIN exit_tokens t ON t.source='v3_games' AND t.game=v.game_id
    WHERE ended_at IS NOT NULL"""

def present(row, catalogue=None):
    mode = row["mode"]
    name = MAPS.get(row["map_hash"],"Downloaded map") if mode=="maps" else row["map"]
    if not name or re.search(r"[a-fA-F0-9]{32}|[a-fA-F0-9]{8}-[a-fA-F0-9-]{27,}",name):
        name="Unknown map"
    out = dict(id=row["id"],mode=mode,map=name,difficulty=row["difficulty"],
               day=row["ended_at"][:10],result=row["result"],seconds=row["seconds"],
               engineSeconds=row["engine_seconds"],resumed=bool(row["resumed"]),
               level=row["level"],interrupted=bool(row["interrupted"]),partial=bool(row["partial"]),
               missionsCompleted=len(json.loads(row['missions'] or '[]')))
    people=json.loads(row['participants'] or '[]')
    out["players"]=len(people)
    local=next((p for p in people if p.get('side')=='local'),{})
    for key in ('unitKills','unitsLost','unitsBuilt','researchCount','researchDuringMatchCount'):
        if type(local.get(key)) is int:out[key]=local[key]
    if catalogue is None:return out
    topics=catalogue.get("campaign" if mode=="campaign" else "skirmish",{})
    labels={}
    out['participants']=[]
    for person in people:
        p,names=public_capture(person,topics)
        fields=['slot','side','unitKills','unitsLost','unitsBuilt','structuresBuilt',
                'structuresLost','structuresDestroyed','researchCount','researchDuringMatchCount']
        safe={k:p[k] for k in fields if k in p}
        # Only report additions when the initial state was observed. Grants may be included.
        field='researchDuringMatch' if 'researchDuringMatch' in p else 'researchCompleted'
        if field in p:
            safe[field]=p[field]
            labels.update({k:names[k] for k in p[field] if k in names})
        out['participants'].append(safe)
    return dict(battle=out,researchLabels=labels)

def read(path,query,modes,catalogue=None):
    try:
        params=parse_qs(query,max_num_fields=7,strict_parsing=True,keep_blank_values=True)
        if any(len(v)!=1 for v in params.values()) or params.pop("history")!=["1"]:raise ValueError
        p={k:v[0] for k,v in params.items()}
        if catalogue is not None:
            if set(p)!={'id'} or not PUBLIC_ID.fullmatch(p["id"]):raise ValueError
        else:
            if set(p)-{'from','to','mode','before','limit','map'}:raise ValueError
            if 'mode' in p and p['mode'] not in modes:raise ValueError
            if 'before' in p and not PUBLIC_ID.fullmatch(p['before']):raise ValueError
            if len(p.get("map",""))>160:raise ValueError
            for key in ('from','to'):
                if key in p and date.fromisoformat(p[key]).isoformat()!=p[key]:raise ValueError
            if p.get('from','')>p.get('to','9999-12-31'):raise ValueError
            limit=int(p.get("limit","15"))
            if not 1<=limit<=30:raise ValueError
    except (ValueError,KeyError) as e:raise InvalidBattleQuery from e
    with closing(sqlite3.connect(f'file:{path}?mode=ro',uri=True,timeout=2)) as db:
        db.row_factory=sqlite3.Row
        db.execute('BEGIN')
        if catalogue is not None:
            row=db.execute(f'SELECT * FROM ({UNION}) WHERE id=?',(p["id"],)).fetchone()
            return present(row,catalogue) if row else None
        checks=["id IS NOT NULL"]
        args=[]
        for key,expr in (("mode","mode="),("map","map="),("from","substr(ended_at,1,10)>="),("to","substr(ended_at,1,10)<=")):
            if key in p:
                checks.append(expr+"?")
                args.append(p[key])
        if 'before' in p:
            row=db.execute(f'SELECT ended_at FROM ({UNION}) WHERE id=?',(p['before'],)).fetchone()
            if not row:raise InvalidBattleQuery
            checks.append('(ended_at,id)<(?,?)')
            args.extend([row[0],p["before"]])
        rows=db.execute(f"""SELECT * FROM ({UNION}) WHERE {' AND '.join(checks)}
                            ORDER BY ended_at DESC,id DESC LIMIT ?""",(*args,limit+1)).fetchall()
        return dict(battles=[present(r) for r in rows[:limit]],nextCursor=rows[limit-1]["id"] if len(rows)>limit else None)

