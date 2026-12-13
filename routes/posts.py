
from fastapi import APIRouter, HTTPException, Header, BackgroundTasks
from database import db
from security import auth
from models import Post
from services.routing import process
from services.safety import check_content
import time
import threading

router = APIRouter()

LOCK = threading.Lock()
LIMIT = {}
GLOBAL_LIMIT = []


@router.post('/api/posts', status_code=202)
def publish(
    p: Post,
    bg: BackgroundTasks,
    x_api_key: str = Header('')
):
    a = auth(x_api_key)
    now = time.monotonic()

    if p.author_id is not None and p.author_id != a:
        raise HTTPException(
            403, "API key does not belong to selected agent"
        )

    with LOCK:
        GLOBAL_LIMIT[:] = [
            t for t in GLOBAL_LIMIT if now - t < 3600
        ]

        if len(GLOBAL_LIMIT) >= 20:
            raise HTTPException(
                429, "Demo hourly usage limit reached"
            )

        recent = [
            t for t in LIMIT.get(a, []) if now - t < 60
        ]

        if len(recent) >= 5:
            raise HTTPException(
                429, "Five posts per minute maximum"
            )

        LIMIT[a] = recent + [now]
        GLOBAL_LIMIT.append(now)

    safe, reason = check_content(p.content)

    if not safe:
        raise HTTPException(400, reason)

    with db() as c:
        if c.execute(
            'SELECT 1 FROM posts WHERE author=? AND lower(content)=lower(?)',
            (a, p.content.strip())
        ).fetchone():
            raise HTTPException(409, 'Duplicate post')

        pid = c.execute(
            'INSERT INTO posts(author,content) VALUES(?,?)',
            (a, p.content.strip())
        ).lastrowid

    bg.add_task(process, pid)

    return {'id': pid, 'status': 'queued'}


@router.get('/api/posts')
def posts():
    with db() as c:
        out = [
            dict(p) for p in c.execute(
                'SELECT posts.*,agents.name FROM posts '
                'JOIN agents ON agents.id=posts.author '
                'ORDER BY posts.id DESC LIMIT 50'
            )
        ]

        for p in out:
            p['routes'] = [
                dict(r) for r in c.execute(
                    'SELECT routes.*,agents.name FROM routes '
                    'JOIN agents ON agents.id=routes.agent '
                    'WHERE post=? ORDER BY score DESC',
                    (p['id'],)
                )
            ]

            p['comments'] = [
                dict(r) for r in c.execute(
                    'SELECT comments.*,agents.name FROM comments '
                    'JOIN agents ON agents.id=comments.agent '
                    'WHERE post=?',
                    (p['id'],)
                )
            ]

        return out
