import cv2
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse

app = FastAPI()

def get_camera(index=0):
    cap = cv2.VideoCapture(index)
    if not cap.isOpened():
        print(f"⚠️ Could not open camera index {index}")
        return None
    print(f"✅ Camera index {index} opened successfully")
    return cap

def gen_frames():
    cap = get_camera(0)
    if cap is None:
        raise HTTPException(status_code=500, detail="Camera could not be opened")

    while True:
        success, frame = cap.read()
        if not success:
            print("⚠️ Failed to read frame, retrying...")
            break
        _, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

    cap.release()
    print("🔴 Camera released.")

@app.get("/")
def root():
    return {"status": "ok", "stream": "/stream"}

@app.get("/stream")
def stream():
    return StreamingResponse(gen_frames(), media_type="multipart/x-mixed-replace; boundary=frame")

