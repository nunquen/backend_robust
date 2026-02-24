"""
!! IMPORTANT !!

DO NOT import this module!
"""

import os
import logging
from pathlib import Path
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from src.app.application import Application  # nopep8

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

env_files_to_try = [
    Path(".env"),
    Path("dot.env"),
    Path("/opt/.env"),
    Path("/opt/dot.env"),
]

loaded = False
for env_file in env_files_to_try:
    if env_file.exists():
        logger.info(f"Loading environment variables from: {env_file}")
        load_dotenv(env_file, override=False)
        loaded = True
        break

if not loaded:
    logger.warning("No .env or dot.env file found. Environment variables must be set externally.")

if os.getenv("LANGSMITH_API_KEY"):
    logger.info("LANGSMITH_API_KEY is available from environment")
else:
    logger.warning("LANGSMITH_API_KEY not found in environment")


application = Application()


@asynccontextmanager
async def initializer(_):
    await application.init()

    yield

    await application.shutdown()


api = application.fastapi(lifespan=initializer)
