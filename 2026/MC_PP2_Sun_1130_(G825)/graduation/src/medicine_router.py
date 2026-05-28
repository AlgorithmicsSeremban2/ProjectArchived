import os
import json
from typing import List, Optional
from fastapi import APIRouter, Request, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

# --- Configuration ---
DATA_FILE = "static/medicines/medicine.json"
templates = Jinja2Templates(directory="templates")

medicine_router = APIRouter(
    prefix="/medicine", 
    tags=["Biology", "Medicine"]
)

# --- Schemas ---
class MedicineSchema(BaseModel):
    name: str
    uses: str
    side_effects: str = Field(..., alias="side-effects")
    url: Optional[str] = None  # Change this line

    class Config:
        populate_by_name = True  # Allows using both 'side_effects' and 'side-effects'

# --- Data Utilities ---
def load_medicines() -> List[dict]:
    """Loads medicine data from the JSON file into memory."""
    if not os.path.exists(DATA_FILE):
        print(f"Warning: {DATA_FILE} not found.")
        return []
    
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"Error loading JSON: {e}")
        return []

# Initialize data in memory once
MEDICINES_DATA = load_medicines()

# --- Routes ---

@medicine_router.get("/", response_class=HTMLResponse)
async def get_medicine_page(request: Request):
    """Renders the base HTML page (no data pre-loaded to keep it fast)."""
    return templates.TemplateResponse(
        request=request,
        name="/maegnah/medicine.html",
        context={"medicines": []}
    )

@medicine_router.get("/api", response_model=List[MedicineSchema])
async def get_medicines_api(
    name: Optional[str] = Query(None), 
    skip: int = 0, 
    limit: int = 6
):
    """
    Paginated API endpoint for infinite scroll and search.
    Usage: /medicine/api?name=aspirin&skip=0&limit=6
    """
    # 1. Filter
    if name:
        query = name.strip().lower()
        filtered = [
            m for m in MEDICINES_DATA 
            if query in m.get("name", "").lower() or query in m.get("uses", "").lower()
        ]
    else:
        filtered = MEDICINES_DATA

    # 2. Paginate
    return filtered[skip : skip + limit]

@medicine_router.get("/search", response_model=List[MedicineSchema])
async def legacy_search(name: str):
    """Legacy search endpoint for single-shot name searches."""
    query = name.strip().lower()
    results = [m for m in MEDICINES_DATA if query in m.get("name", "").lower()]
    
    if not results:
        raise HTTPException(status_code=404, detail="Medicine not found")
    
    return results