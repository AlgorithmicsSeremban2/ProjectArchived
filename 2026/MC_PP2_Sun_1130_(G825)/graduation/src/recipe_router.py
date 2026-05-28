import os
import json
from typing import List, Optional
from fastapi import APIRouter, Request, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

recipe_router = APIRouter(prefix="/mira/recipe", tags=["Recipe Finder"])
templates = Jinja2Templates(directory="templates")

class RecipeSchema(BaseModel):
    name: str
    servings: Optional[int] = 1
    prep_time: Optional[str] = "N/A"
    cook_time: Optional[str] = "N/A"
    ingredients: List[str]
    steps: List[str]
    image_url: Optional[str] = None

# Load data once
DATA_FILE = "static/recipes/recipes.json"
def load_recipes():
    if not os.path.exists(DATA_FILE): return []
    with open(DATA_FILE, "r") as f:
        return json.load(f).get("recipes", [])

RECIPES = load_recipes()

@recipe_router.get("/", response_class=HTMLResponse)
async def get_main_page(request: Request):
    return templates.TemplateResponse(request, "mira/recipes/recipe.html")

@recipe_router.get("/api", response_model=List[RecipeSchema])
async def get_recipes_api(
    item: Optional[str] = Query(None), 
    skip: int = 0, 
    limit: int = 6
):
    """Paginated API for search and infinite scroll."""
    if item:
        q = item.lower().strip()
        filtered = [r for r in RECIPES if q in r['name'].lower() or any(q in i.lower() for i in r['ingredients'])]
    else:
        filtered = RECIPES
    return filtered[skip : skip + limit]

@recipe_router.get("/detail/{recipe_name}", response_class=HTMLResponse)
async def get_details(request: Request, recipe_name: str):
    """Finds the specific recipe by name for the detail page."""
    recipe = next((r for r in RECIPES if r["name"] == recipe_name), None)
    return templates.TemplateResponse(request, "mira/recipes/recipe2.html", {"recipe": recipe})