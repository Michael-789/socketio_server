import os
import random

import socketio
import eventlet
import uuid
from eventlet import greenthread

import enum_p
from SimObj import SimObj

# Create the Socket.IO server (use eventlet mode)
sio = socketio.Server(cors_allowed_origins="*", async_mode="eventlet")
app = socketio.WSGIApp(sio)

socketio_host = os.getenv("SOCKETIO_SERVER", "localhost")
socketio_port = int(os.getenv("SOCKETIO_PORT", "5000"))

connected_clients = set()

@sio.event
def connect(sid, environ):
    print(f" Client connected: {sid}")
    connected_clients.add(sid)
    # sio.emit("server_message", {"data": "Welcome!"}, to=sid)

@sio.event
def disconnect(sid):
    print(f"Client disconnected: {sid}")
    connected_clients.discard(sid)

@sio.event
def client_message(sid, data):
    print(f"Received from {sid}: {data}")
    # sio.emit("server_message", {"data": f"Server got your message: {data['data']}"}, to=sid)
def create_data(i):
    obj = SimObj()
    obj.message_id = str(uuid.uuid4())
    obj.location_altitude = 410
    obj.location_longitude = 34.4386 + i * 0.001
    obj.location_latitude = 31.45378 + i * 0.001
    obj.classification = enum_p.DetectionTypeClassification(random.randint(0, 3)).name

    return obj

def create_and_publish_data():
    """Continuously send JSON messages to all connected clients."""
    i = 0
    while True:
        if connected_clients:
            obj = create_data(i)
            json = obj.serialize_to_string()
            print(f"Sending: {json}")
            sio.emit("server_message", json)
            i = i + 1
            if i > 10:
                i = 0
        greenthread.sleep(1)

# Start the background sender in eventlet thread
eventlet.spawn(create_and_publish_data)

if __name__ == "__main__":
    print(f" Socket.IO server running on http://{socketio_host}:{socketio_port}")
    eventlet.wsgi.server(eventlet.listen((socketio_host, socketio_port)), app)