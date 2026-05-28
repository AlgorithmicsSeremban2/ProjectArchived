from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Dict, Any
from uuid import uuid4
import asyncio
import json

tow_router = APIRouter(prefix="/tow", tags=["Tug Of War"])
templates = Jinja2Templates(directory="templates")

# --- Models ---
class CreateGame(BaseModel):
    target_n: int = 20

class JoinGame(BaseModel):
    name: str

class UpdateTeam(BaseModel):
    team: str  # "A", "B", or "spectator"

# --- In-Memory Database ---
games: Dict[str, Dict[str, Any]] = {}

# --- Helper Logic ---
async def broadcast_game(game_id: str):
    if game_id not in games: return
    game = games[game_id]

    stats = {"A": 0, "B": 0}
    for p in game["players"].values():
        if p["team"] in stats:
            stats[p["team"]] += 1
    
    payload = {
        "type": "UPDATE",
        "game_id": game_id,
        "counter": game["counter"],
        "target": game["target_n"],
        "target_n": game["target_n"],
        "active": game["active"],
        "winner": game.get("winner"),
        "stats": stats, 
        "players": {pid: {"name": p["name"], "team": p["team"]} for pid, p in game["players"].items()}
    }

    for ws in list(game["connections"].values()):
        try:
            await ws.send_json(payload)
        except:
            pass

async def terminate_game(game_id: str, reason: str):
    """Notifies all clients and deletes game state."""
    if game_id not in games: return
    game = games[game_id]
    
    for ws in list(game["connections"].values()):
        try:
            await ws.send_json({"type": "TERMINATED", "reason": reason})
            await ws.close()
        except: pass
    
    if game_id in games:
        del games[game_id]

# --- UI Routes ---
@tow_router.get("/", response_class=HTMLResponse)
async def get_lobby(request: Request):
    return templates.TemplateResponse("tow/index.html", {"request": request})

@tow_router.get("/host", response_class=HTMLResponse)
async def get_host_ui(request: Request):
    return templates.TemplateResponse("tow/host.html", {"request": request})

@tow_router.get("/player", response_class=HTMLResponse)
async def get_player_ui(request: Request):
    return templates.TemplateResponse("tow/player.html", {"request": request})

# --- Action Endpoints ---
@tow_router.post("/create")
async def create_game(config: CreateGame):
    game_id = str(uuid4())[:6].upper()
    host_token = f"HOST_{str(uuid4())[:8]}" # Distinguish host from player IDs
    games[game_id] = {
        "host_id": host_token,
        "target_n": config.target_n,
        "counter": 0,
        "active": False,
        "winner": None,
        "players": {}, 
        "connections": {}
    }
    return {"game_id": game_id, "host_token": host_token}

@tow_router.post("/{game_id}/join")
async def join_game(game_id: str, player: JoinGame):
    if game_id not in games:
        raise HTTPException(status_code=404, detail="Game not found")
    
    player_id = str(uuid4())[:8]
    # Initialize player metadata (WebSocket added during handshake)
    games[game_id]["players"][player_id] = {"name": player.name, "team": "spectator"}
    return {"player_id": player_id}

@tow_router.get("/check/{game_id}")
async def check_game(game_id: str):
    """Checks if a game room exists and is joinable."""
    exists = game_id.upper() in games
    return {
        "exists": exists,
        "game_id": game_id.upper() if exists else None
    }

# --- Real-time (WebSocket) ---
@tow_router.websocket("/ws/{game_id}/{client_id}")
async def game_socket(websocket: WebSocket, game_id: str, client_id: str):
    if game_id not in games:
        await websocket.close(code=4004)
        return

    await websocket.accept()
    game = games[game_id]
    game["connections"][client_id] = websocket
    is_host = (client_id == game["host_id"])
    
    try:
        await broadcast_game(game_id)
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")
            p_info = game["players"].get(client_id)

            # 1. Host-Only Administrative Actions
            if is_host:
                if msg_type == "START":
                    game.update({"active": True, "counter": 0, "winner": None})
                elif msg_type == "RESET":
                    game.update({"active": False, "counter": 0, "winner": None})
                elif msg_type == "CHANGE_TARGET":
                    new_target = data.get("target_n")
                    if isinstance(new_target, int) and new_target > 0:
                        game["target_n"] = new_target
                elif msg_type == "DELETE_GAME":
                    await terminate_game(game_id, "Host ended the session.")
                    return

            # 2. Universal Game Actions (Pulling)
            if msg_type == "PULL" and game["active"] and p_info:
                move = 1 if p_info["team"] == "A" else -1 if p_info["team"] == "B" else 0
                game["counter"] += move
                
                # Unified Win Check
                if abs(game["counter"]) >= game["target_n"]:
                    game["active"] = False
                    game["winner"] = "A" if game["counter"] >= game["target_n"] else "B"

            # 3. Player-Only Actions
            elif msg_type == "SWITCH_TEAM" and not is_host:
                if not game["active"] and p_info:
                    game["players"][client_id]["team"] = data.get("team", "spectator")

            await broadcast_game(game_id)

    except WebSocketDisconnect:
        if is_host:
            await terminate_game(game_id, "Host connection lost.")
        elif game_id in games:
            game["connections"].pop(client_id, None)
            game["players"].pop(client_id, None)
            await broadcast_game(game_id)