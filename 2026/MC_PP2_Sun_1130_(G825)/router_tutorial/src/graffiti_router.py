import os
import json
from fastapi import APIRouter, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

# --- Setup ---
templates = Jinja2Templates(directory="templates")
graffiti_router = APIRouter(prefix="/graffiti", tags=["Graffiti"])
DB_FILE = "drawings_db.json"

# --- Part 1: The "Bouncer" (Data Validation) ---
class Dot(BaseModel):
    x: int
    y: int
    color: str = "black"

# --- Part 2: Persistence ---
def load_db():
    if not os.path.exists(DB_FILE): return []
    with open(DB_FILE, "r") as f:
        try: return json.load(f)
        except: return []

def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)

# --- Part 3: Real-Time Hub ---
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

# --- Part 4: The API Methods ---

@graffiti_router.get("/", response_class=HTMLResponse)
async def get_canvas(request: Request):
    return templates.TemplateResponse("graffiti.html", {"request": request})

@graffiti_router.post("/draw")
async def add_graffiti(dot: Dot): # Using the Pydantic Model here!
    """
    When someone clicks, this 'saves' the dot and tells everyone else.
    """
    drawings_db = load_db()
    drawings_db.append(dot.dict())
    save_db(drawings_db)
    
    await manager.broadcast({"type": "DRAW", "data": dot.dict()})
    return {"status": "Painted!", "data": dot}

@graffiti_router.delete("/clear")
async def clear_canvas():
    save_db([]) 
    await manager.broadcast({"type": "CLEAR"})
    return {"status": "Boom! Canvas wiped."}

# --- Part 5: The Live Connection ---

@graffiti_router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Give the new user all the old drawings immediately
        history = load_db()
        await websocket.send_json({"type": "INIT", "data": history})
        
        # Keep the connection alive
        while True:
            await websocket.receive_text() 
    except WebSocketDisconnect:
        manager.disconnect(websocket)