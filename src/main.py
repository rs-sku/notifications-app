import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import uvicorn
from fastapi import FastAPI

from src.api.routers import router
from src.db.db_conf import close_orm, init_orm

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    logging.basicConfig(level=logging.INFO)
    logger.info("Startup")
    await init_orm()
    yield
    await close_orm()
    logger.info("Shutdown")


app = FastAPI(lifespan=lifespan)
app.include_router(router)

if __name__ == "__main__":
    uvicorn.run(app)
