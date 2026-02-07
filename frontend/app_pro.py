import streamlit as st
import requests
import os
import time

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Multimodal AI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown(, unsafe_allow_html=True)

st.markdown(, unsafe_allow_html=True)

if "response" not in st.session_state:
    st.session_state.response = None

col_main, col_side = st.columns([3, 1])

with col_main:
    st.markdown('<div class="section-label">💬 Your Question</div>', unsafe_allow_html=True)
    user_query = st.text_area(
        label="Query",
        placeholder="Ask anything about your uploaded content...",
        height=90,
        label_visibility="collapsed"
    )
    
    st.markdown("<div style='height: 1rem'></div>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">📎 Add Context</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("##### 📷 Image")
        uploaded_image = st.file_uploader("img", type=["jpg", "jpeg", "png", "webp"], key="img", label_visibility="collapsed")
        if uploaded_image:
            st.image(uploaded_image, use_container_width=True)
    
    with col2:
        st.markdown("##### 🎙️ Audio")
        uploaded_audio = st.file_uploader("aud", type=["wav", "mp3", "m4a"], key="aud", label_visibility="collapsed")
        recorded_audio = st.audio_input("rec", key="rec")
        if uploaded_audio:
            st.audio(uploaded_audio)
        elif recorded_audio:
            st.audio(recorded_audio)
    
    with col3:
        st.markdown("##### 🎥 Video")
        uploaded_video = st.file_uploader("vid", type=["mp4", "mov", "avi"], key="vid", label_visibility="collapsed")
        if uploaded_video:
            st.video(uploaded_video)
    
    st.markdown("<div style='height: 0.75rem'></div>", unsafe_allow_html=True)
    
    active = []
    if user_query.strip(): active.append("Text")
    if uploaded_image: active.append("Image")
    if uploaded_audio or recorded_audio: active.append("Audio")
    if uploaded_video: active.append("Video")
    
    if active:
        st.markdown(f, unsafe_allow_html=True)
    
    if st.button("✨ Analyze with AI", disabled=len(active) == 0, use_container_width=True):
        with st.status("Processing...", expanded=True) as status:
            st.write("Preparing inputs...")
            files, data = [], {}
            
            if user_query.strip(): data["text"] = user_query
            if uploaded_image: files.append(("image", (uploaded_image.name, uploaded_image.getvalue(), uploaded_image.type)))
            if uploaded_audio: files.append(("audio", (uploaded_audio.name, uploaded_audio.getvalue(), uploaded_audio.type)))
            elif recorded_audio: files.append(("audio", ("recording.wav", recorded_audio.getvalue(), "audio/wav")))
            if uploaded_video: files.append(("video", (uploaded_video.name, uploaded_video.getvalue(), uploaded_video.type)))
            
            time.sleep(0.3)
            st.write("Analyzing...")
            
            try:
                response = requests.post(f"{API_URL}/api/process", data=data, files=files if files else None, timeout=180)
                if response.status_code == 200:
                    st.session_state.response = response.json()
                    status.update(label="Done", state="complete", expanded=False)
                else:
                    st.error(f"Error: {response.text}")
                    status.update(label="Error", state="error")
            except Exception as e:
                st.error(f"Connection failed: {e}")
                status.update(label="Error", state="error")
    
    st.markdown("<div style='height: 1rem'></div>", unsafe_allow_html=True)
    
    if st.session_state.response:
        result = st.session_state.response
        st.markdown('<div class="response-header"><span class="response-title">🤖 Response</span></div>', unsafe_allow_html=True)
        
        if result.get("response"):
            st.markdown(result["response"])
        else:
            st.info("No response. Try again.")
        
        with st.expander("Details"):
            if result.get("image_analysis"): st.caption(f"Image: {result['image_analysis']}")
            if result.get("audio_transcription"): st.caption(f"Audio: {result['audio_transcription']}")

with col_side:
    st.markdown(, unsafe_allow_html=True)
    
    st.markdown(, unsafe_allow_html=True)

st.markdown('<div class="footer-text">Powered by BLIP · Whisper · Gemini</div>', unsafe_allow_html=True)
