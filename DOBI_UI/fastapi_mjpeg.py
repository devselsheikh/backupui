# fastapi_mjpeg.py
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
import time
from camera.camera_stream import CameraStream

app = FastAPI(title="DOBI Camera MJPEG")

# Allow your Streamlit (same host) to connect; adapt origins if remote access needed
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change to specific origin(s) for production
    allow_methods=["GET"],
    allow_headers=["*"],
)

# single global camera instance
CAM = CameraStream(src=0, width=None, height=None, fps=20)

def mjpeg_generator():
    """
    Yields multipart MJPEG frames read from the CAM instance.
    """
    boundary = b"--frame"
    while True:
        jpeg = CAM.get_jpeg_bytes()
        if jpeg is None:
            # If no frame yet, sleep shortly and retry
            time.sleep(0.05)
            continue
        yield (b'%s\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n' % (boundary, len(jpeg))) + jpeg + b'\r\n'

@app.on_event("startup")
def startup_event():
    # start camera thread
    CAM.start()

@app.on_event("shutdown")
def shutdown_event():
    CAM.stop()

@app.get("/")
def index():
    return {"status": "ok", "stream": "/stream"}

@app.get("/stream")
def stream():
    """
    Returns a multipart/x-mixed-replace stream suitable for <img src="..."> and browsers.
    Important: run uvicorn with --workers 1 so only this process accesses the camera.
    """
    return Response(content=mjpeg_generator(), media_type='multipart/x-mixed-replace; boundary=frame')

