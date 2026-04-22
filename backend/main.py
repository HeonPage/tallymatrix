import os
import json
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
from contec_driver import ContecPIO
from matrix_engine import TallyMatrix

MOCK_MODE = os.environ.get("MOCK_DRIVER", "true").lower() == "true"
NUM_OUTPUTS = int(os.environ.get("NUM_OUTPUTS", "16"))
NUM_SOURCES = int(os.environ.get("NUM_SOURCES", "8"))
STATE_FILE = os.path.join(os.path.dirname(__file__), "state.json")

app = FastAPI(title="Tally Matrix Controller")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

pio = ContecPIO(mock=MOCK_MODE)
matrix = TallyMatrix(num_sources=NUM_SOURCES, num_outputs=NUM_OUTPUTS)
clients: list[WebSocket] = []


def save_state():
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(matrix.to_dict(), f)
    os.replace(tmp, STATE_FILE)


def load_state():
    if not os.path.exists(STATE_FILE):
        return
    try:
        with open(STATE_FILE) as f:
            matrix.load_dict(json.load(f))
    except Exception:
        pass


load_state()


# ── Models ──────────────────────────────────────────────────────────────────

class RouteRequest(BaseModel):
    source: int
    channels: list[int]

class ActivateRequest(BaseModel):
    source: int
    active: bool

class LabelRequest(BaseModel):
    kind: str          # "source" | "output"
    index: int
    label: str

class DirectOutputRequest(BaseModel):
    channel: int
    value: bool


# ── Broadcast ───────────────────────────────────────────────────────────────

async def broadcast(payload: dict):
    dead = []
    for ws in clients:
        try:
            await ws.send_text(json.dumps(payload))
        except Exception:
            dead.append(ws)
    for ws in dead:
        clients.remove(ws)


def apply_outputs():
    """Compute matrix output and write to hardware."""
    lit = matrix.compute_output()
    for ch in range(NUM_OUTPUTS):
        pio.set_output(ch, ch in lit)
    return lit


# ── REST API ─────────────────────────────────────────────────────────────────

@app.get("/api/state")
def get_state():
    return {
        "mock": MOCK_MODE,
        "num_sources": NUM_SOURCES,
        "num_outputs": NUM_OUTPUTS,
        "routes": matrix.matrix,
        "active_sources": list(matrix.active),
        "lit_outputs": list(matrix.compute_output()),
        "source_labels": matrix.source_labels,
        "output_labels": matrix.output_labels,
    }


@app.post("/api/route")
async def set_route(req: RouteRequest):
    matrix.route(req.source, req.channels)
    lit = apply_outputs()
    save_state()
    await broadcast({"type": "state_update", "data": get_state()})
    return {"ok": True, "lit_outputs": list(lit)}


@app.post("/api/activate")
async def activate_source(req: ActivateRequest):
    if req.active:
        matrix.activate(req.source)
    else:
        matrix.deactivate(req.source)
    lit = apply_outputs()
    save_state()
    await broadcast({"type": "state_update", "data": get_state()})
    return {"ok": True, "lit_outputs": list(lit)}


@app.post("/api/clear")
async def clear_all():
    matrix.clear()
    apply_outputs()
    save_state()
    await broadcast({"type": "state_update", "data": get_state()})
    return {"ok": True}


@app.post("/api/label")
async def set_label(req: LabelRequest):
    if req.kind == "source":
        matrix.source_labels[req.index] = req.label
    else:
        matrix.output_labels[req.index] = req.label
    save_state()
    await broadcast({"type": "state_update", "data": get_state()})
    return {"ok": True}


@app.post("/api/output/direct")
async def direct_output(req: DirectOutputRequest):
    """Force a single output channel on/off (debug use)."""
    pio.set_output(req.channel, req.value)
    save_state()
    await broadcast({"type": "state_update", "data": get_state()})
    return {"ok": True}


# ── WebSocket ────────────────────────────────────────────────────────────────

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    clients.append(websocket)
    # Send current state on connect
    await websocket.send_text(json.dumps({"type": "state_update", "data": get_state()}))
    try:
        while True:
            await websocket.receive_text()   # keep alive
    except WebSocketDisconnect:
        clients.remove(websocket)


# ── Static frontend ───────────────────────────────────────────────────────────

DIST = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
if os.path.exists(DIST):
    app.mount("/assets", StaticFiles(directory=os.path.join(DIST, "assets")), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        return FileResponse(os.path.join(DIST, "index.html"))
