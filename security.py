from fastapi import HTTPException
from database import db
def auth(key):
    with db() as c: a=c.execute('SELECT * FROM agents WHERE token=? AND active=1',(key,)).fetchone()
    if not a: raise HTTPException(401,'Invalid agent key')
    return a['id']
