"""Local Qwen billing evidence with bounded details and permanent month totals."""
from __future__ import annotations
import hashlib, json, os
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from ..config import DATA

_lock = Lock()
DETAILS = DATA / 'qwen-ledger' / 'events.jsonl'
MONTHLY = DATA / 'qwen-ledger' / 'monthly.json'
STATUSES = {'unknown', 'submitted', 'succeeded', 'failed', 'cancelled'}

def _parse_stamp(value):
    """Parse ISO timestamps to timezone-aware datetimes; naive values are treated as UTC."""
    if isinstance(value, datetime):
        stamp=value
    else:
        try: stamp=datetime.fromisoformat(str(value).replace('Z','+00:00'))
        except (TypeError,ValueError): return None
    return stamp if stamp.tzinfo else stamp.replace(tzinfo=timezone.utc)

def payload_hash(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()

def event(request_id, payload_hash, status='unknown', provider_id=None, cost=None, *, model=None, usage=None,
          cost_evidence=None, called_at=None, provider='Qwen'):
    if status not in STATUSES: raise ValueError('invalid ledger status')
    if not request_id or not payload_hash: raise ValueError('request_id and payload_hash required')
    stamp = called_at or datetime.now(timezone.utc).isoformat()
    parsed = _parse_stamp(stamp)
    if parsed is None: raise ValueError('invalid called_at')
    stamp = parsed.isoformat()
    return {'request_id':request_id, 'payload_sha256':payload_hash, 'status':status, 'provider':provider,
            'provider_id':provider_id, 'model':model, 'usage':usage, 'estimated_cost':cost,
            'cost':cost, 'cost_evidence':cost_evidence,
            'called_at':stamp, 'created_at':stamp}

def _read_events():
    if not DETAILS.is_file(): return []
    result=[]
    for line in DETAILS.read_text('utf-8').splitlines():
        try:
            value=json.loads(line)
            if isinstance(value,dict): result.append(value)
        except json.JSONDecodeError: continue
    return result

def _read_monthly():
    if not MONTHLY.is_file(): return {}
    try:
        value=json.loads(MONTHLY.read_text('utf-8'))
        return value if isinstance(value,dict) else {}
    except (OSError,json.JSONDecodeError): return {}

def _cost(value):
    try: return float(value or 0)
    except (TypeError,ValueError): return 0.0

def _summarize(records, monthly):
    for record in records:
        month=record['called_at'][:7]
        summary=monthly.setdefault(month, {'month':month,'calls':0,'succeeded':0,'failed':0,'unknown':0,
            'estimated_cost':None,'known_cost_calls':0,'unknown_cost_calls':0,'zero_cost_calls':0,'models':{},'usage':{}})
        summary['calls'] += 1
        status=record.get('status','unknown');summary[status]=summary.get(status,0)+1
        cost=record.get('estimated_cost')
        try: amount=float(cost) if cost is not None else None
        except (TypeError,ValueError): amount=None
        if amount is None:
            summary['unknown_cost_calls']=summary.get('unknown_cost_calls',0)+1
        else:
            summary['known_cost_calls']=summary.get('known_cost_calls',0)+1
            if amount == 0: summary['zero_cost_calls']=summary.get('zero_cost_calls',0)+1
            summary['estimated_cost']=round((summary.get('estimated_cost') or 0)+amount,10)
        model=record.get('model') or 'unknown';summary['models'][model]=summary['models'].get(model,0)+1
        for key, amount in (record.get('usage') or {}).items():
            if isinstance(amount,(int,float)): summary['usage'][key]=summary['usage'].get(key,0)+amount
    return monthly

def append(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a',encoding='utf8') as stream: stream.write(json.dumps(record,ensure_ascii=False,separators=(',',':'))+'\n')

def record(record):
    DETAILS.parent.mkdir(parents=True,exist_ok=True)
    with _lock:
        existing=next((value for value in _read_events() if value.get('request_id')==record.get('request_id')),None)
        if existing: return existing
        append(DETAILS,record)
        now = datetime.now(timezone.utc)
        month_index = now.year * 12 + now.month - 1 - 11
        cutoff = datetime(month_index // 12, month_index % 12 + 1, 1, tzinfo=timezone.utc)
        current=[]
        for value in _read_events():
            stamp=_parse_stamp(value.get('called_at'))
            if stamp is None: continue
            if stamp>=cutoff: current.append(value)
        temporary=DETAILS.with_suffix('.tmp')
        with temporary.open('w',encoding='utf8') as stream:
            for value in current: stream.write(json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n')
        os.replace(temporary,DETAILS)
        monthly=_summarize([record],_read_monthly())
        temporary=MONTHLY.with_suffix('.tmp')
        with temporary.open('w',encoding='utf8') as stream:
            stream.write(json.dumps(monthly,ensure_ascii=False,indent=2)+'\n')
            stream.flush();os.fsync(stream.fileno())
        os.replace(temporary,MONTHLY)
    return record

def query_details(since=None, until=None, limit=200):
    since=_parse_stamp(since) if since else None
    until=_parse_stamp(until) if until else None
    result=[]
    for value in _read_events():
        stamp=_parse_stamp(value.get('called_at'))
        if stamp is None: continue
        if since and stamp<since or until and stamp>until: continue
        result.append(value)
    return result[-limit:]

def query_monthly():
    values=_read_monthly();return [values[key] for key in sorted(values)]
