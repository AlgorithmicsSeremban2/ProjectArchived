import os
import json
from typing import List, Optional
from fastapi import APIRouter, Request, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

# --- Configuration ---
templates = Jinja2Templates(directory="templates")

jingyang_router = APIRouter(
    prefix="/jingyang", 
    tags=["Just Use", "User general"]
)

@jingyang_router.get("/", response_class=HTMLResponse)
async def get_jingyang_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="/jingyang/portfolio.html",
    )

@jingyang_router.get("/notes", response_class=HTMLResponse)
async def get_jingyang_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="/jingyang/notes.html",
    )
