import os
import json
from typing import List, Optional
from fastapi import APIRouter, Request, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

# --- Configuration ---
templates = Jinja2Templates(directory="templates")

portfolio_router = APIRouter(
    prefix="", 
    tags=["Just Use", "User general"]
)

@portfolio_router.get("/mira", response_class=HTMLResponse)
async def get_micah_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="/mira/portfolio.html",
    )

@portfolio_router.get("/neha", response_class=HTMLResponse)
async def get_micah_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="/neha/portfolio.html",
    )

@portfolio_router.get("/maegnah", response_class=HTMLResponse)
async def get_micah_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="/maegnah/portfolio.html",
    )
