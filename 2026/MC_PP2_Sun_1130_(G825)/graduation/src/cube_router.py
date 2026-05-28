import os
import json
from typing import List, Optional
from fastapi import APIRouter, Request, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

# --- Configuration ---
templates = Jinja2Templates(directory="templates")

cube_router = APIRouter(
    prefix="/micah", 
    tags=["Just Use", "User general"]
)

@cube_router.get("/", response_class=HTMLResponse)
async def get_micah_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="/micah/portfolio.html",
    )

@cube_router.get("/cube", response_class=HTMLResponse)
async def get_micah_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="/micah/cube.html",
    )
