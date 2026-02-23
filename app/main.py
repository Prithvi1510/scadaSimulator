from fastapi import FastAPI
from app.controllers import park_overview

app = FastAPI(title="Simulation API")

app.include_router(park_overview.router)

