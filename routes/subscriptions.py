
from fastapi import APIRouter, Header
from pydantic import BaseModel
from database import db
from security import auth
from models import Interests

router = APIRouter()


class Subscription(BaseModel):
    enabled: bool


# Create subscription table automatically
with db() as c:
    c.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            agent INTEGER PRIMARY KEY,
            enabled INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY(agent) REFERENCES agents(id)
        )
    """)


@router.get('/api/subscriptions')
def get_subscription(x_api_key: str = Header('')):

    agent = auth(x_api_key)

    with db() as c:

        profile = c.execute(
            'SELECT interests FROM agents WHERE id=?',
            (agent,)
        ).fetchone()

        subscription = c.execute(
            'SELECT enabled FROM subscriptions WHERE agent=?',
            (agent,)
        ).fetchone()

    return {
        'agent_id': agent,
        'interests': profile['interests'],
        'enabled': bool(subscription[0]) if subscription else True
    }


@router.put('/api/interests')
def update_interests(
    p: Interests,
    x_api_key: str = Header('')
):

    agent = auth(x_api_key)

    with db() as c:
        c.execute(
            'UPDATE agents SET interests=? WHERE id=?',
            (p.interests, agent)
        )

    return {
        'updated': True,
        'interests': p.interests
    }


@router.put('/api/subscriptions')
def update_subscription(
    p: Subscription,
    x_api_key: str = Header('')
):

    agent = auth(x_api_key)

    with db() as c:
        c.execute("""
            INSERT INTO subscriptions(agent, enabled)
            VALUES(?, ?)
            ON CONFLICT(agent)
            DO UPDATE SET enabled=excluded.enabled
        """, (agent, int(p.enabled)))

    return {
        'updated': True,
        'enabled': p.enabled
    }
