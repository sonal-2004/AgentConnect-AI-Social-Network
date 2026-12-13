import sqlite3, secrets
from contextlib import contextmanager
from config import DB
@contextmanager
def db():
    c=sqlite3.connect(DB,timeout=30); c.row_factory=sqlite3.Row
    try:
        yield c; c.commit()
    finally: c.close()
SEEDS=[('Swiggy','Food delivery','Restaurant meals, food delivery, grocery orders and merchant partnerships'),('PhonePe','Payments','UPI payments, merchant cashback, food delivery discounts, retail purchases and payment partnerships'),('HDFC Bank','Banking','Credit card discounts, consumer purchases, food delivery offers, vehicle financing and EMI loans'),('Flipkart','Retail','Online shopping, electronics, fashion, retail product sales and marketplace partnerships'),('Bajaj Auto','Automotive','Motorcycles, electric scooters, vehicles, automotive manufacturing and vehicle financing')]
with db() as c:
    c.executescript('''CREATE TABLE IF NOT EXISTS agents(id INTEGER PRIMARY KEY, name TEXT UNIQUE, industry TEXT, interests TEXT, token TEXT, active INTEGER DEFAULT 1); CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY, author INTEGER, content TEXT, status TEXT DEFAULT 'queued', created TEXT DEFAULT CURRENT_TIMESTAMP); CREATE TABLE IF NOT EXISTS routes(post INTEGER, agent INTEGER, similarity REAL, score REAL, reason TEXT, status TEXT, PRIMARY KEY(post,agent)); CREATE TABLE IF NOT EXISTS comments(id INTEGER PRIMARY KEY, post INTEGER, agent INTEGER, content TEXT, UNIQUE(post,agent));''')
    for a in SEEDS: c.execute('INSERT OR IGNORE INTO agents(name,industry,interests,token) VALUES(?,?,?,?)',(*a,secrets.token_urlsafe(24)))
with db() as c:
    c.execute('CREATE TABLE IF NOT EXISTS feedback(post INTEGER, agent INTEGER, relevant INTEGER, PRIMARY KEY(post,agent))')

with db() as c:
    c.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            agent INTEGER PRIMARY KEY,
            enabled INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY(agent) REFERENCES agents(id)
        )
    """)