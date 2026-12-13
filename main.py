from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from config import ROOT
from routes import agents, posts, notifications, subscriptions, feedback

app = FastAPI(title='AgentConnect', version='2.0')
for module in (agents, posts, notifications, subscriptions, feedback):
    app.include_router(module.router)
app.mount('/', StaticFiles(directory=ROOT/'static', html=True), name='ui')
