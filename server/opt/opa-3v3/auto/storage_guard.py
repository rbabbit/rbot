"""RBot learning only. The lobby history database is separate."""
import sqlite3,shutil
from pathlib import Path
MAX_BYTES=8*1024*1024
RESERVE=512*1024*1024
def bound(c):
 c.execute("PRAGMA temp_store=MEMORY")
 size=c.execute('PRAGMA page_size').fetchone()[0]
 pages=MAX_BYTES//size
 if c.execute('PRAGMA max_page_count='+str(pages)).fetchone()[0]>pages:
  raise sqlite3.DatabaseError('RBot learning database over budget')
def install(db):
 with sqlite3.connect(db,timeout=4) as c:
  bound(c)
  c.execute('BEGIN IMMEDIATE')
  for table,key,n,limit in [('games','id',256,4*1024*1024),('models','k',32,512*1024)]:
   c.execute(f'CREATE TABLE IF NOT EXISTS {table}({key} TEXT PRIMARY KEY,data TEXT NOT NULL)')
   # Also enforce bounds for already-running writers on the old connection code.
   c.execute(f"""CREATE TRIGGER IF NOT EXISTS rb_{table}_check BEFORE INSERT ON {table}
    WHEN length(CAST(NEW.data AS BLOB))>32768 OR length(CAST(NEW.{key} AS BLOB))>160
      OR (SELECT page_count FROM pragma_page_count)*(SELECT page_size FROM pragma_page_size)>7864320
         AND (SELECT freelist_count FROM pragma_freelist_count)<32
    BEGIN SELECT RAISE(ABORT,'RBot training storage guard'); END""")
   trim=f"""DELETE FROM {table} WHERE rowid IN (
    SELECT rid FROM (SELECT rowid AS rid,row_number() OVER w AS rn,
     sum(length(CAST(data AS BLOB))) OVER w AS used FROM {table}
     WINDOW w AS (ORDER BY rowid DESC ROWS UNBOUNDED PRECEDING))
    WHERE rn>{n} OR used>{limit})"""
   c.execute(f'CREATE TRIGGER IF NOT EXISTS rb_{table}_trim AFTER INSERT ON {table} BEGIN {trim}; END')
   c.execute(trim)
 c.close()
def space(db):
 return shutil.disk_usage(Path(db).parent).free>=RESERVE
if __name__=='__main__':
 from mp_learning import DB
 if not space(DB):raise SystemExit('Low disk space')
 install(DB)
