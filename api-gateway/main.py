from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import List
import json
import asyncio
import redis.asyncio as redis
from common.config import settings

app = FastAPI(title="Market Simulation API Gateway")

# Redis connection for real-time updates
redis_client = redis.from_url(settings.REDIS_URL)

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@app.get("/")
async def root():
    return {"message": "Market Simulation API is running"}

@app.websocket("/ws/trades")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

async def redis_listener():
    """Listens to Redis for new trade events and broadcasts them via WebSockets."""
    pubsub = redis_client.pubsub()
    await pubsub.subscribe("market_trades")
    
    async for message in pubsub.listen():
        if message["type"] == "message":
            trade_data = message["data"].decode("utf-8")
            await manager.broadcast(trade_data)

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(redis_listener())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
