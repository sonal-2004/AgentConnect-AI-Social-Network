from fastapi import APIRouter, HTTPException, Header, BackgroundTasks
from database import db
from security import auth
router=APIRouter()
from models import Feedback
@router.put('/api/posts/{pid}/feedback')
def feedback(pid:int,p:Feedback,x_api_key:str=Header('')):
    a=auth(x_api_key)
    with db() as c:
        if not c.execute("SELECT 1 FROM routes WHERE post=? AND agent=? AND status IN ('engaged','ignored','notified_error')",(pid,a)).fetchone(): raise HTTPException(404,'Notification not found')
        c.execute('INSERT OR REPLACE INTO feedback VALUES(?,?,?)',(pid,a,int(p.relevant)))
    return {'recorded':True}
