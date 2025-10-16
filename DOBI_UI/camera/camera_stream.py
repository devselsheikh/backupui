from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import cv2
from ultralytics import YOLO
import time

app = FastAPI()

# ---------------------
#  YOLO + Camera Setup
# ---------------------
model = YOLO("best.pt")  # your model
print("✅ YOLOv8 model loaded successfully.")

camera_index = 0
cap = cv2.VideoCapture(camera_index)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
cap.set(cv2.CAP_PROP_FPS, 10)

if not cap.isOpened():
    raise RuntimeError(f"❌ Failed to open camera at index {camera_index}")
print(f"✅ Camera index {camera_index} opened successfully")

# ---------------------
#  Stream Generator
# ---------------------
def generate_frames():
    frame_count = 0
    last_annotated = None
    last_time = time.time()

    while True:
        success, frame = cap.read()
        if not success:
            continue

        frame_count += 1

        # Run YOLO every 3rd frame (adjust as needed)
        if frame_count % 3 == 0:
            results = model(frame, stream=False, verbose=False)
            last_annotated = results[0].plot()
        elif last_annotated is not None:
            annotated_frame = last_annotated
        else:
            annotated_frame = frame

        # Simple FPS limiter (10 fps max output)
        now = time.time()
        if now - last_time < 0.1:
            continue
        last_time = now

        # Encode to JPEG
        ret, buffer = cv2.imencode(".jpg", annotated_frame)
        if not ret:
            continue

        frame_bytes = buffer.tobytes()
        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n")

# ---------------------
#  FastAPI Endpoints
# ---------------------
@app.get("/stream")
def stream():
    return StreamingResponse(generate_frames(),
                             media_type="multipart/x-mixed-replace; boundary=frame")

@app.get("/")
def root():
    return {"status": "ok", "stream": "/stream"}

