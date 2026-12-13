from fastapi import APIRouter, HTTPException, Header, BackgroundTasks
from database import db
from security import auth
router=APIRouter()
@router.get('/api/inbox')
def inbox(x_api_key:str=Header('')):
    a=auth(x_api_key)
    with db() as c: return [dict(r) for r in c.execute("SELECT routes.*,posts.content FROM routes JOIN posts ON posts.id=routes.post WHERE agent=? AND routes.status IN ('engaged','ignored','notified_error')",(a,))]
