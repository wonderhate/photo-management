"""Pure source health classification for synthetic checks."""
from pathlib import Path
def inspect(path, expected_hash=None, observed_hash=None):
    p=Path(path)
    try:
        if not p.exists(): return {"state":"missing"}
        if not p.is_file(): return {"state":"unreadable"}
    except OSError:
        return {"state":"unreadable"}
    if expected_hash and observed_hash is None: return {"state":"unreadable"}
    if expected_hash and observed_hash and expected_hash != observed_hash: return {"state":"changed"}
    return {"state":"healthy"}
