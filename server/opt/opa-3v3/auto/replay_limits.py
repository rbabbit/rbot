"""Rendered views have two compressed streams. Raw ZIP limits stay unchanged."""
# Final Warzone clocks are milliseconds. The public catalogue stores whole seconds.
MIN_SECONDS = 600

def qualifies(seconds):
 return type(seconds) is int and seconds >= MIN_SECONDS

def qualifies_ms(elapsed):
 return type(elapsed) is int and elapsed >= MIN_SECONDS*1000

def short_ms(elapsed):
 # Malformed clocks must never authorise deletion.
 return type(elapsed) is int and 0 <= elapsed < MIN_SECONDS*1000

VIEW_LIMIT=96*1024**2
def archive_limit(name):
 return VIEW_LIMIT if name.endswith('.r4') else 34*1024**2
