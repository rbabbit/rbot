"""Rendered views have two compressed streams. Raw ZIP limits stay unchanged."""
VIEW_LIMIT=96*1024**2
def archive_limit(name):
 return VIEW_LIMIT if name.endswith('.r4') else 34*1024**2
