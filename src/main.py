from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.interface.api import router as api_router
from src.infra.database import init_db
from src.scheduler import start_scheduler

app = FastAPI(title="Crypto Fractal Analysis Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")

@app.on_event("startup")
async def on_startup():
    # Initialize DB (create tables)
    await init_db()
    # Start scheduler
    start_scheduler()

@app.get("/")
def read_root():
    return {"message": "Welcome to Crypto Fractal Analysis Service"}
