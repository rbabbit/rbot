"""Lobby registration and actual match starts. Compact rosters and winner flags only."""
import json
import sqlite3
import sys
import time
from pathlib import Path


class History:
    def __init__(self, root, rbot_eligible=None):
        self.db = sqlite3.connect(root / 'lobby.sqlite3', isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.create_function('rbot_eligible',1,rbot_eligible or (lambda _id: True))
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS settings(
                id INTEGER PRIMARY KEY CHECK(id=1), map TEXT, enabled INTEGER);
            INSERT OR IGNORE INTO settings VALUES(1,'opa',1);
            CREATE TABLE IF NOT EXISTS games(
                id INTEGER PRIMARY KEY, lobby TEXT UNIQUE NOT NULL,
                map TEXT NOT NULL, port INTEGER, hosted INTEGER NOT NULL,
                played INTEGER, closed INTEGER, result TEXT);
            CREATE TABLE IF NOT EXISTS rosters(game INTEGER PRIMARY KEY, names TEXT NOT NULL,
                winners INTEGER NOT NULL DEFAULT 0);
            CREATE TABLE IF NOT EXISTS bot_versions(game INTEGER PRIMARY KEY, version TEXT NOT NULL);
        """)

    def recover(self):
        self.db.execute("UPDATE games SET closed=?, result='Interrupted' WHERE closed IS NULL",
                        (int(time.time()),))
        return tuple(self.db.execute('SELECT map,enabled FROM settings').fetchone())

    def select(self, key, enabled):
        self.db.execute('UPDATE settings SET map=?, enabled=?', (key, enabled))

    def record(self, room):
        if not room.lobby:
            return
        if not room.registered:
            self.db.execute('INSERT OR IGNORE INTO games(lobby,map,port,hosted) VALUES(?,?,?,?)',
                            (room.lobby, room.key, room.port, int(time.time())))
            if getattr(room, 'bot_version', ''):
                self.db.execute('INSERT OR IGNORE INTO bot_versions(game,version) SELECT id,? FROM games WHERE lobby=?',
                                (room.bot_version, room.lobby))
            room.registered = True
        if room.started and not room.logged_start:
            self.db.execute('UPDATE games SET played=? WHERE lobby=?', (room.started, room.lobby))
            if room.names:
                self.db.execute('INSERT OR IGNORE INTO rosters(game,names) SELECT id,? FROM games WHERE lobby=?',
                                (json.dumps(room.names, ensure_ascii=False), room.lobby))
            room.logged_start = True

    def result(self, room, names, winners):
        if not room.lobby or room.reason:
            return
        self.db.execute("""UPDATE games SET played=COALESCE(played,?) WHERE lobby=?""",
                        (room.started,room.lobby))
        self.db.execute("""INSERT OR REPLACE INTO rosters(game,names,winners)
                        SELECT id,?,? FROM games WHERE lobby=?""",
                        (json.dumps(names,ensure_ascii=False),winners,room.lobby))

    def close(self, room):
        if room.lobby:
            result = room.reason or ('Finished' if room.finished else
                                     'Exited' if room.started else 'Closed')
            self.db.execute('UPDATE games SET closed=?, result=? WHERE lobby=?',
                            (int(time.time()), result, room.lobby))

    def page(self, page):
        # Keep the private record of opened rooms, independent of rated battles.
        total, played = self.db.execute('''SELECT COUNT(*), COUNT(CASE WHEN
            map!='rbot' OR closed IS NULL OR (result='Finished' AND rbot_eligible(id))
            THEN played END) FROM games''').fetchone()
        rows = self.db.execute('''SELECT games.id,map,port,hosted,played,closed,result,names,
                                  CASE WHEN map='rbot' AND NOT rbot_eligible(games.id) THEN 0 ELSE winners END AS winners,
                                  bot_versions.version AS botVersion
                                  FROM games LEFT JOIN rosters ON games.id=rosters.game
                                  LEFT JOIN bot_versions ON games.id=bot_versions.game
                                  ORDER BY hosted DESC,games.id DESC LIMIT 10 OFFSET ?''',
                               (page*10,))
        wins, losses = self.db.execute('''SELECT COUNT(CASE WHEN winners=1 THEN 1 END),
                  COUNT(CASE WHEN winners=2 THEN 1 END) FROM rosters JOIN games ON games.id=game
                  WHERE map='rbot' AND played IS NOT NULL AND result='Finished' AND rbot_eligible(games.id)''').fetchone()
        return dict(hosted=total, played=played, rbot=dict(wins=wins, losses=losses), history=[dict(row, names=json.loads(row['names'] or '[]')) for row in rows])

    def public_results(self):
        rows = self.db.execute("""SELECT played,names,winners,result
            FROM games JOIN rosters ON games.id=game
            WHERE map='rbot' AND played IS NOT NULL AND closed IS NOT NULL AND rbot_eligible(games.id)
            ORDER BY played DESC,id DESC""")
        from auto.public_matches import listed
        matches = []
        for played, names, mask, result in rows:
            players = json.loads(names)
            if not listed(players, mask, result):
                continue
            outcome = {1:'win',2:'loss'}[mask]
            matches.append(dict(date=played,opponent=players[1],outcome=outcome))
        return matches

    def publish(self, target):
        if target is None:
            return
        try:
            temp = target.with_suffix('.tmp')
            temp.write_text(json.dumps(self.public_results(),separators=(',',':')))
            temp.chmod(0o644)
            temp.replace(target)
        except (OSError, sqlite3.Error, ValueError, TypeError):
            print('Unable to update public RBot results')

    def import_journal(self, entries):
        # Only used for the original Opa-only journal before the first upgrade.
        previous = {}
        for entry in entries:
            event = json.loads(entry)
            try:
                rooms = json.loads(event['MESSAGE'])['rooms']
            except (KeyError, TypeError, ValueError):
                continue
            now = int(event['__REALTIME_TIMESTAMP']) // 1000000
            current = {}
            for port, room in rooms.items():
                lobby = room.get('lobby')
                if not lobby:
                    continue
                current[port] = lobby
                self.db.execute('INSERT OR IGNORE INTO games(lobby,map,port,hosted) VALUES(?,?,?,?)',
                                (lobby, 'opa', int(port), now))
                if room['phase'] == 'playing':
                    self.db.execute('UPDATE games SET played=COALESCE(played,?) WHERE lobby=?',
                                    (now, lobby))
            for key, old in previous.items():
                if current.get(key) != old:
                    self.db.execute("UPDATE games SET closed=?,result='Closed' WHERE lobby=? AND closed IS NULL",
                                    (now, old))
            previous = current


if __name__ == '__main__':
    if sys.argv[1:] != ['--import-opa-journal']:
        raise SystemExit('Expected --import-opa-journal')
    history = History(Path('/var/lib/opa-3v3'))
    history.import_journal(sys.stdin)
    print('Imported lobby records:', history.page(0)['hosted'])
    history.db.close()
