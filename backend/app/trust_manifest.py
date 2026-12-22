"""Versioned sidecar backup manifest. No credentials or original bytes."""
import json
from datetime import datetime, timezone

SCHEMA_VERSION=1
def build_manifest(runtime, app_version, included, excluded, managed_dirs=()):
    return {"schema_version":SCHEMA_VERSION,"runtime":runtime,"app_version":app_version,"created_at":datetime.now(timezone.utc).isoformat(),"included_categories":list(included),"excluded_categories":list(excluded),"external_originals_policy":"reference-only-not-copied","managed_dirs":list(managed_dirs),"dpapi_excluded":True}
def write_manifest(path, manifest):
    if manifest.get("dpapi_excluded") is not True: raise ValueError("DPAPI credentials cannot be included")
    tmp=path.with_suffix(path.suffix+".tmp"); tmp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8"); tmp.replace(path); return path
