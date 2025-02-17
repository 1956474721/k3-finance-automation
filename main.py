import os
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
import requests
import httpx
import json
from typing import Any, Dict
# Load environment variables from .env file

from fastapi import FastAPI, HTTPException, Depends, Query
from pydantic import BaseModel
import requests
import copy
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from fas_app.controller import k3_controller

load_dotenv()

app = FastAPI()
app.include_router(k3_controller.router)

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
