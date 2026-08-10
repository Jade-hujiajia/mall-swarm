import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from config import AGENT_PORT, AGENT_HOST, NACOS_ENABLED
from routes.agent import router as agent_router
from services.nacos_client import register_to_nacos, deregister_from_nacos

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if NACOS_ENABLED:
        register_to_nacos()
    logger.info(f"mall-agent service started on {AGENT_HOST}:{AGENT_PORT}")
    yield
    if NACOS_ENABLED:
        deregister_from_nacos()
    logger.info("mall-agent service stopped")


app = FastAPI(
    title="mall-agent",
    description="Intelligent Shopping Guide Agent based on LangGraph",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(agent_router, prefix="/mall-agent")


@app.get("/")
async def root():
    return FileResponse("static/index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=AGENT_HOST, port=AGENT_PORT, reload=True)
