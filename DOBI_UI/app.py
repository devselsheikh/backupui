# app.py
import streamlit as st

st.set_page_config(page_title="DOBI UI - Live Stream", layout="wide")
st.title("📡 DOBI UI — Live USB Camera Stream")

st.markdown("""
This feed is streamed from the **FastAPI backend (MJPEG)** running on port **8000**.
Make sure `uvicorn fastapi_mjpeg:app` is active in another terminal.
""")

# Stream URL (change to your Pi's IP if accessing remotely)
stream_url = "http://localhost:8000/stream"

# Embed MJPEG stream
st.markdown(
    f"""
    <div style="display:flex; justify-content:center;">
        <img src="{stream_url}" width="640" height="480" />
    </div>
    """,
    unsafe_allow_html=True,
)

