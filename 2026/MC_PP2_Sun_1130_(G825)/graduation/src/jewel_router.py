import os
import json
from typing import List, Optional
from fastapi import APIRouter, Request, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

# --- Configuration ---
templates = Jinja2Templates(directory="templates")

jewel_router = APIRouter(
    prefix="/jewel", 
    tags=["Just Use", "User general"]
)

@jewel_router.get("/", response_class=HTMLResponse)
async def get_jewel_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="/jewel/portfolio.html",
    )

@jewel_router.get("/hero", response_class=HTMLResponse)
async def get_jewel_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="/jewel/hero.html",
    )

@jewel_router.get("/lab", response_class=HTMLResponse)
async def get_jewel_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="/jewel/gravity.html",
    )
