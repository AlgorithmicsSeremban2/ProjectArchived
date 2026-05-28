import asyncio
import time
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

# --- MODEL DEFINITION ---
class PetState(BaseModel):
    name: str = "Egg"
    hue: int = 200
    is_hatched: bool = False
    is_alive: bool = True
    egg_taps: int = 5
    
    hunger: float = 100.0
    energy: float = 100.0
    boredom: float = 0.0
    
    fav_food: str = "Snack"
    fav_toy: str = "Ball"
    decay_rate: float = 1.0
    decay_multiplier: int = 1  # 1, 2, or 4
    
    # Timer updates
    last_update: float = Field(default_factory=time.time)
    simulated_uptime: float = 0.0  # Replaced game_start_time to support fast-forwarding
    survival_seconds: int = 0

    def get_ui_data(self):
        data = self.model_dump()
        data["overall_happiness"] = (self.hunger + self.energy + (100 - self.boredom)) / 3
        return data

    def apply_decay(self, seconds: float):
        if not self.is_hatched or not self.is_alive or self.name == "Egg":
            return
        
        # Calculate effective rate based on multiplier
        effective_rate = self.decay_rate * self.decay_multiplier * seconds
        
        self.hunger = max(0, self.hunger - effective_rate)
        self.energy = max(0, self.energy - (effective_rate * 0.5))
        self.boredom = min(100, self.boredom + (effective_rate * 1.2))
        
        if self.hunger <= 0 or self.energy <= 0 or self.boredom >= 100:
            self.is_alive = False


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
                continue

# --- STATE ---
current_pet = PetState()
templates = Jinja2Templates(directory="templates")
pet_router = APIRouter(prefix="/pet", tags=["Virtual Pet"])
manager = ConnectionManager()

async def background_tick():
    while True:
        if current_pet.is_alive and current_pet.is_hatched:
            now = time.time()
            elapsed = now - current_pet.last_update
            current_pet.last_update = now
            
            current_pet.apply_decay(elapsed)
            
            if current_pet.name != "Egg":
                # Accelerate the timer when sped up
                current_pet.simulated_uptime += (elapsed * current_pet.decay_multiplier)
                current_pet.survival_seconds = int(current_pet.simulated_uptime)
            
            await manager.broadcast({"type": "TICK", "data": current_pet.get_ui_data()})
        await asyncio.sleep(0.5)

# --- ROUTES ---
@pet_router.get("/", response_class=HTMLResponse)
async def get_game(request: Request):
    return templates.TemplateResponse(request, "/neha/pet.html")

@pet_router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    global current_pet
    try:
        await websocket.send_json({"type": "UPDATE", "data": current_pet.get_ui_data()})
        
        while True:
            data = await websocket.receive_json()
            cmd = data.get("action")

            if cmd == "setup":
                now = time.time()
                current_pet.name = data.get("name", "Mochi")
                current_pet.fav_food = data.get("fav_food", "Fish")
                current_pet.fav_toy = data.get("fav_toy", "Laser")
                current_pet.hue = int(data.get("hue", 200))
                current_pet.decay_rate = float(data.get("decay", 1.0))
                current_pet.decay_multiplier = 1
                current_pet.last_update = now
                current_pet.simulated_uptime = 0.0  # Reset accelerated timer
                current_pet.survival_seconds = 0
                current_pet.is_alive = True

            elif cmd == "cycle_decay":
                if current_pet.decay_multiplier == 1:
                    current_pet.decay_multiplier = 2
                elif current_pet.decay_multiplier == 2:
                    current_pet.decay_multiplier = 4
                else:
                    current_pet.decay_multiplier = 1

            elif cmd == "hatch" and not current_pet.is_hatched:
                current_pet.egg_taps -= 1
                if current_pet.egg_taps <= 0:
                    current_pet.is_hatched = True
                    current_pet.last_update = time.time()

            elif cmd == "feed" and current_pet.is_alive:
                current_pet.hunger = min(100, current_pet.hunger + 20)
                current_pet.energy = max(0, current_pet.energy - 5)

            elif cmd == "play" and current_pet.is_alive:
                current_pet.boredom = max(0, current_pet.boredom - 25)
                current_pet.hunger = max(0, current_pet.hunger - 10)
                current_pet.energy = max(0, current_pet.energy - 15)
                
            elif cmd == "sleep" and current_pet.is_alive:
                # Sleep replenishes energy greatly but makes the pet slightly hungry
                current_pet.energy = min(100, current_pet.energy + 30)
                current_pet.hunger = max(0, current_pet.hunger - 5)

            await manager.broadcast({"type": "UPDATE", "data": current_pet.get_ui_data()})
    except WebSocketDisconnect:
        manager.disconnect(websocket)