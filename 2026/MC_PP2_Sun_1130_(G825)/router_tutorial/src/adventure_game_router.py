from fastapi import Request, APIRouter, Query
from fastapi.responses import HTMLResponse, PlainTextResponse, JSONResponse
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="templates")
adventure_router = APIRouter(prefix="", tags=["API Learning Quest"])

# --- ROOM 1: THE VISUAL (HTMLResponse) ---
@adventure_router.get("/", response_class=HTMLResponse)
async def lobby(request: Request):
    """
    CONSUMER: You see a GUI (Graphic User Interface).
    DEVELOPER: Use HTMLResponse to serve templates/rendered pages to browsers.
    """
    return templates.TemplateResponse("index.html", {"request": request})

# --- ROOM 2: THE RAW DATA (PlainTextResponse) ---
@adventure_router.get("/scroll", response_class=PlainTextResponse)
async def reading_scroll(request: Request):
    """
    CONSUMER: This is 'Raw Text'. No formatting, just pure information.
    DEVELOPER: PlainTextResponse is lightweight for logs or simple status checks.
    """
    return (
        "THE SCROLL OF PATHS\n"
        "To find the secret, you must target a specific ID.\n"
        "Try calling: /adventure/scroll/7"
    )

# --- ROOM 3: DYNAMIC PATHS (Path Parameters) ---
@adventure_router.get("/scroll/{page_id}", response_class=PlainTextResponse)
async def read_page(page_id: int):
    """
    CONSUMER: Putting a value in the URL path targets a specific 'Resource'.
    DEVELOPER: {page_id} is a Path Parameter. FastAPI validates it is an 'int'.
    """
    if page_id == 7:
        return "You found the hidden text! Go talk to the Oracle at /adventure/oracle"
    return f"Page {page_id} is blank. Try a different number (Hint: Lucky 7)."

# --- ROOM 4: THE DATA EXCHANGE (JSONResponse) ---
@adventure_router.get("/oracle", response_class=JSONResponse)
async def oracle_wisdom():
    """
    CONSUMER: This is JSON (JavaScript Object Notation). It is how apps 'talk' to each other.
    DEVELOPER: JSONResponse returns a dictionary that can be parsed by any frontend framework.
    """
    return {
        "entity": "The Oracle",
        "message": "I only speak in Key-Value pairs.",
        "quest": "Enter the Inner Sanctum at /adventure/sanctum/{your_name}",
        "hint": "You can add a '?title=Mage' to change how the guards see you."
    }

# --- ROOM 5: THE FINAL GATE (Query Parameters) ---
@adventure_router.get("/sanctum/{hero_name}", response_class=PlainTextResponse)
async def inner_sanctum(hero_name: str, title: str = "Commoner"):
    """
    CONSUMER: '?title=xxx' is a Query Parameter. It 'filters' or 'modifies' the request.
    DEVELOPER: Optional parameters are defined as function arguments with default values.
    """
    return (
        f"The gates creak open for {hero_name} the {title}.\n"
        "CONGRATULATIONS: You have mastered GET requests, Path Params, and Query Params!"
    )