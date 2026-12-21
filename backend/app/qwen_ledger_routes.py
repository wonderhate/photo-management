from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query

from .services import qwen_ledger

router = APIRouter(prefix="/api/qwen/ledger", tags=["qwen ledger"])


def _date(value: str | None):
    if value is None:
        return None
    try:
        value = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise HTTPException(422, "日期格式无效") from error
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


@router.get("")
def details(since: str | None = Query(None), until: str | None = Query(None), limit: int = Query(200, ge=1, le=2000)):
    return {"events": qwen_ledger.query_details(_date(since), _date(until), limit)}


@router.get("/monthly")
def monthly():
    return {"months": qwen_ledger.query_monthly()}
