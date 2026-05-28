import asyncio
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware

from src.pet_router import pet_router, background_tick
from src.cube_router import cube_router
from src.jewel_router import jewel_router
from src.recipe_router import recipe_router
from src.medicine_router import medicine_router
from src.jingyang_router import jingyang_router
from src.portfolio_router import portfolio_router


app = FastAPI(title="FastAPI Full Demo with Pydantic and Users UI")

# --- Mount static files ---
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# --- CORS Setup ---
origins = [
    # "http://localhost:3000",
    # "http://localhost:5173",
    # "http://127.0.0.1:5173",
    # "http://localhost:8000",
    # "http://127.0.0.1:8000",
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(pet_router)          # Neha
app.include_router(cube_router)         # Micah
app.include_router(jewel_router)        # Jewel
app.include_router(recipe_router)       # Mira
app.include_router(medicine_router)     # Maegnah
app.include_router(jingyang_router)     # Jing Yang
app.include_router(portfolio_router)     # Mira, Neha, Maegnah

# Neha's Dependencies
@app.on_event("startup")
async def startup_event():
    asyncio.create_task(background_tick())

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse("static/portfolios/favicon.ico")

@app.get("/")
async def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
    )

# --- Run Uvicorn ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
    # uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
