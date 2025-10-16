# app_mjpeg.py
import streamlit as st

st.set_page_config(page_title="DOBI UI - Live", layout="wide")
st.title("🎥 DOBI UI — Live MJPEG Feed")

st.markdown("""
This page embeds the MJPEG stream served by FastAPI.
Make sure the FastAPI server (uvicorn fastapi_mjpeg:app --host 0.0.0.0 --port 8000 --workers 1) is running.
""")

mjpeg_url = st.text_input("MJPEG URL", value="http://localhost:8000/stream")
st.markdown("If you're accessing from another machine in the network, replace `localhost` with the Pi's IP.")

html = f"""
<div style="width:100%; display:flex; justify-content:center">
  <img src="{mjpeg_url}" style="max-width:100%; height:auto; border:1px solid #ddd;" />
</div>
"""
st.components.v1.html(html, height=480, scrolling=False)

