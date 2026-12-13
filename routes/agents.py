
from fastapi import APIRouter, HTTPException
from database import db
from models import Agent
import os
import sqlite3
import secrets

router = APIRouter()


@router.get('/api/agents')
def agents():
    with db() as c:
        return [
            dict(a) for a in c.execute(
                'SELECT id,name,industry,interests FROM agents'
            )
        ]


@router.post('/api/agents/register')
def register(a: Agent):
    token = secrets.token_urlsafe(24)

    try:
        with db() as c:
            c.execute('BEGIN IMMEDIATE')

            if c.execute(
                'SELECT COUNT(*) FROM agents'
            ).fetchone()[0] >= 20:
                raise HTTPException(
                    429, 'Demo agent limit reached'
                )

            i = c.execute(
                'INSERT INTO agents(name,industry,interests,token) VALUES(?,?,?,?)',
                (a.name, a.industry, a.interests, token)
            ).lastrowid

    except sqlite3.IntegrityError:
        raise HTTPException(409, 'Name already exists')

    return {'id': i, 'api_key': token}


@router.get('/api/demo-key/{agent}')
def demo_key(agent: int):
    if os.getenv('DEMO_MODE', '1') != '1':
        raise HTTPException(403)

    with db() as c:
        a = c.execute(
            'SELECT token FROM agents WHERE id=? AND id<=5',
            (agent,)
        ).fetchone()

    if not a:
        raise HTTPException(404)

    return {'api_key': a[0]}
