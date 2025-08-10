import socketio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import users, messages
from datetime import datetime
import pytz

# Create Socket.IO server
sio = socketio.AsyncServer(
    async_mode="asgi",   # explicitly set async mode
    cors_allowed_origins="*"
)

# Create FastAPI app
fastapi_app = FastAPI()

# Middleware
fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
fastapi_app.include_router(users.router, prefix="/users", tags=["Users"])
fastapi_app.include_router(messages.router, prefix="/messages", tags=["Messages"])

# Test route
@fastapi_app.get("/test-time")
def test_time():
    india_timezone = pytz.timezone("Asia/Kolkata")
    ist_time = datetime.now(india_timezone)
    return {
        "time": ist_time.strftime("%d-%b-%Y %I:%M:%S %p %Z")
    }

# Socket.IO events
connected_users = {}


@sio.event
async def connect(sid, environ):
    print(f"User connected: {sid}")

@sio.event
async def disconnect(sid):
    print(f"User disconnected: {sid}")
    for user_id in list(connected_users):
        if connected_users[user_id] == sid:
            del connected_users[user_id]

@sio.event
async def register(sid, data):
    user_id = data.get("user_id")
    if user_id:
        connected_users[user_id] = sid
        print(f"Registered user {user_id} with SID {sid}")

@sio.event
async def send_message(sid, data):
    receiver_sid = connected_users.get(data.get("receiver_id"))
    if receiver_sid:
        await sio.emit("receive_message", data, to=receiver_sid)

# Combine Socket.IO and FastAPI into one ASGI app
app = socketio.ASGIApp(sio, other_asgi_app=fastapi_app)
