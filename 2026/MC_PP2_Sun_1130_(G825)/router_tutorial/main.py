from fastapi import FastAPI
from src.adventure_router import adventure_router
from src.graffiti_router import graffiti_router
from src.tow_router import tow_router
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="FastAPI Full Demo with Pydantic and Users UI")

# --- Mount static files ---
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(adventure_router)
app.include_router(graffiti_router)
app.include_router(tow_router)

# --- Run Uvicorn ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
    # uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)