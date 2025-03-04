import os
import warnings

warnings.filterwarnings("ignore")

from dotenv import load_dotenv
from typing import Any, Dict
from fastapi import FastAPI
from pydantic import BaseModel
from starlette.middleware.cors import CORSMiddleware

from app.controller.api_v1 import api_v1_router
from app.exception.exceptions import register_exception_handlers

# Load environment variables from .env file


load_dotenv()

app = FastAPI()
app.include_router(api_v1_router)


class Config(BaseModel):
    app_name: str
    project_env: str
    api_version: str


def get_config() -> Config:
    return Config(
        app_name=os.getenv("APP_NAME", "finance-automation-service"),
        project_env=os.getenv("PROJECT_ENV", "dev"),
        api_version=os.getenv("API_VERSION", "dev")
    )


# CORS设置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)


class Healthz(BaseModel):
    name: str
    env: str
    version: str


class DataRequest(BaseModel):
    data: Dict[str, Any]


@app.get("/healthz")
def handle_healthz() -> Healthz:
    config = get_config()
    return Healthz(
        name=config.app_name,
        env=config.project_env,
        version=config.api_version
    )


if __name__ == '__main__':
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8080)
