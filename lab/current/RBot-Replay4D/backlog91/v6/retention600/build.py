from pathlib import Path
s=Path('rbarchive.py').read_text()
s=s.replace(" target=PUBLIC/f'{i}.json.gz'", " if 0<=int(report['gameTime'])<600000:return\n target=PUBLIC/f'{i}.json.gz'",1)
s=s.replace(" if recover and not stats.exists():", """ if type(elapsed) is not int or elapsed<0:raise ValueError('invalid replay clock')
 if elapsed<MIN_SECONDS*1000:
  if stats.exists() and not short_replay(dest):raise ValueError('duration conflict')
  if not closed or path.is_symlink() or path.read_bytes()!=raw:return
  path.unlink()
  stats.unlink(missing_ok=True)
  return
 if recover and not stats.exists():""")
s=s.replace("  for i,port,start,closed,names,mask in rows:\n   z=", "  for i,port,start,closed,names,mask in rows:\n   z=")
s=s.replace("   nz=z.stat()", """   # The running host may have saved its report using the older module.
   if s.is_file() and not s.is_symlink() and not z.exists() and not v.exists() and z.name not in db4 and v.name not in db4:
    if short_replay(z):
     s.unlink()
     continue
   nz=z.stat()""")
s=s.replace("return not qualifies(seconds)", "return 0<=seconds<MIN_SECONDS")
assert 'duration conflict' in s and 's.unlink()' in s and '600000' in s
Path('archive.next').write_bytes(s.encode())
s=Path('rbbox.py').read_text().replace(' for p in pending:\n  try:',""" import rbarchive
 for p in pending:
  try:
   z=p.with_suffix('.zip')
   if rbarchive.short_replay(z):continue
   if not z.exists() and not z.with_suffix('.json.gz').exists():continue""")
assert 'short_replay' in s
Path('box.next').write_bytes(s.encode())
