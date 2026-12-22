"""Same-origin API for isolated synthetic desktop demo sessions."""
import httpx
from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import FileResponse

from .demo_service import SAMPLE_NAME, sessions

router = APIRouter(prefix='/api/demo', tags=['isolated synthetic demo'])


@router.post('/sessions', status_code=201)
def create_session():
    return sessions.create()


@router.get('/sessions/{session_id}/assets/lumina-generated-demo.png')
def sample_asset(session_id: str):
    record = sessions.get(session_id)
    path = record['path'] / 'assets' / SAMPLE_NAME
    if not path.is_file():
        raise HTTPException(404, '示例素材不存在')
    return FileResponse(path, media_type='image/png', filename=SAMPLE_NAME)


@router.delete('/sessions/{session_id}', status_code=204)
def dispose_session(session_id: str):
    sessions.dispose(session_id)
    return Response(status_code=204)


@router.api_route('/proxy/{session_id}/{path:path}', methods=['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS'], include_in_schema=False)
async def proxy(session_id: str, path: str, request: Request):
    try:
        record = sessions.get(session_id)
    except KeyError:
        raise HTTPException(404, '示例会话已结束')
    headers = {
        'X-PhotoCollection-Session': record['child_session'],
        'X-PhotoCollection-Library': record['child_library'],
    }
    if request.headers.get('content-type'):
        headers['Content-Type'] = request.headers['content-type']
    async with httpx.AsyncClient(trust_env=False, timeout=120) as client:
        response = await client.request(
            request.method,
            record['api_base'] + '/api/' + path,
            params=request.query_params,
            content=await request.body(),
            headers=headers,
        )
    forwarded = {
        key: response.headers[key]
        for key in ('content-type', 'content-disposition', 'cache-control',
                    'x-photocollection-session', 'x-photocollection-library')
        if key in response.headers
    }
    return Response(content=response.content, status_code=response.status_code, headers=forwarded)
