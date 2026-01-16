"""
Multimodal AI - Professional Dark Theme Frontend
A production-ready interface for multimodal AI processing.
"""

import streamlit as st
import requests
import os
import time

# Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")

# Page Configuration
st.set_page_config(
    page_title="Multimodal AI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Professional Dark Theme CSS
st.markdown("""
<style>
    /* Import Professional Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap');
    
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Dark Theme Base */
    .stApp {
        background: #0a0a0f;
    }
    
    /* Hide Streamlit Branding */
    #MainMenu, footer, header {visibility: hidden;}
    
    /* Header */
    .app-header {
        display: flex;
        align-items: center;
        padding: 1.5rem 0;
        border-bottom: 1px solid rgba(255,255,255,0.08);
        margin-bottom: 2rem;
    }
    
    .app-logo {
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    
    .app-logo-icon {
        font-size: 1.75rem;
    }
    
    .app-logo-text {
        font-size: 1.25rem;
        font-weight: 500;
        color: #ffffff;
        letter-spacing: -0.02em;
    }
    
    .app-logo-badge {
        background: rgba(139, 92, 246, 0.15);
        color: #a78bfa;
        font-size: 0.6rem;
        font-weight: 500;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Section Labels */
    .section-label {
        font-size: 0.7rem;
        font-weight: 500;
        color: rgba(255,255,255,0.4);
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 0.75rem;
    }
    
    /* Cards */
    .card {
        background: rgba(255,255,255,0.03);
        border-radius: 12px;
        padding: 1.25rem;
        border: 1px solid rgba(255,255,255,0.06);
        margin-bottom: 1rem;
    }
    
    .card-title {
        font-size: 0.65rem;
        font-weight: 500;
        color: rgba(255,255,255,0.5);
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 0.75rem;
    }
    
    .card p {
        font-size: 0.8rem;
        font-weight: 400;
        color: rgba(255,255,255,0.6);
        line-height: 1.5;
        margin: 0;
    }
    
    .card strong {
        font-weight: 500;
        color: rgba(255,255,255,0.8);
    }
    
    /* Active Inputs Indicator */
    .active-inputs {
        background: rgba(34, 197, 94, 0.08);
        border: 1px solid rgba(34, 197, 94, 0.2);
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin-bottom: 1.25rem;
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    
    .active-inputs-label {
        font-size: 0.75rem;
        font-weight: 400;
        color: rgba(34, 197, 94, 0.9);
    }
    
    .input-chip {
        background: rgba(34, 197, 94, 0.1);
        border: 1px solid rgba(34, 197, 94, 0.25);
        border-radius: 6px;
        padding: 0.35rem 0.6rem;
        font-size: 0.7rem;
        font-weight: 500;
        color: #4ade80;
    }
    
    /* Response Section */
    .response-header {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 1rem;
        padding-bottom: 0.75rem;
        border-bottom: 1px solid rgba(255,255,255,0.06);
    }
    
    .response-title {
        font-size: 0.8rem;
        font-weight: 500;
        color: rgba(255,255,255,0.9);
    }
    
    /* Streamlit Component Overrides */
    .stTextArea textarea {
        background: rgba(255,255,255,0.03) !important;
        color: rgba(255,255,255,0.9) !important;
        border-radius: 10px !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        font-size: 0.9rem !important;
        font-weight: 400 !important;
        padding: 1rem !important;
        line-height: 1.5 !important;
    }
    
    .stTextArea textarea:focus {
        border-color: rgba(139, 92, 246, 0.5) !important;
        box-shadow: 0 0 0 2px rgba(139, 92, 246, 0.1) !important;
    }
    
    .stTextArea textarea::placeholder {
        color: rgba(255,255,255,0.3) !important;
        font-weight: 400 !important;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #7c3aed 0%, #6366f1 100%) !important;
        color: white !important;
        font-weight: 500 !important;
        font-size: 0.85rem !important;
        padding: 0.7rem 1.5rem !important;
        border-radius: 8px !important;
        border: none !important;
        width: 100% !important;
        transition: all 0.15s ease !important;
        box-shadow: 0 2px 8px rgba(124, 58, 237, 0.25) !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 12px rgba(124, 58, 237, 0.35) !important;
    }
    
    .stButton > button:disabled {
        background: rgba(255,255,255,0.05) !important;
        color: rgba(255,255,255,0.3) !important;
        box-shadow: none !important;
    }
    
    /* File Uploader */
    .stFileUploader {
        background: rgba(255,255,255,0.02) !important;
        border: 1px dashed rgba(255,255,255,0.1) !important;
        border-radius: 10px !important;
    }
    
    .stFileUploader:hover {
        border-color: rgba(139, 92, 246, 0.4) !important;
        background: rgba(139, 92, 246, 0.03) !important;
    }
    
    .stFileUploader label, .stFileUploader span {
        color: rgba(255,255,255,0.5) !important;
        font-weight: 400 !important;
        font-size: 0.8rem !important;
    }
    
    /* Markdown Text */
    .stMarkdown, .stMarkdown p {
        color: rgba(255,255,255,0.75) !important;
        font-weight: 400 !important;
        line-height: 1.6 !important;
    }
    
    .stMarkdown h5 {
        color: rgba(255,255,255,0.6) !important;
        font-weight: 500 !important;
        font-size: 0.75rem !important;
        margin-bottom: 0.5rem !important;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: rgba(255,255,255,0.03) !important;
        color: rgba(255,255,255,0.7) !important;
        font-weight: 400 !important;
        font-size: 0.8rem !important;
        border-radius: 8px !important;
    }
    
    .streamlit-expanderContent {
        background: rgba(255,255,255,0.02) !important;
        border-color: rgba(255,255,255,0.05) !important;
    }
    
    /* Status Widget */
    div[data-testid="stStatusWidget"] {
        background: rgba(255,255,255,0.03) !important;
        border-color: rgba(255,255,255,0.08) !important;
        border-radius: 10px !important;
    }
    
    /* Audio */
    audio {
        filter: invert(0.9) hue-rotate(180deg);
        width: 100% !important;
        border-radius: 6px;
        height: 40px;
    }
    
    /* Image */
    .stImage {
        border-radius: 10px;
        overflow: hidden;
    }
    
    /* Caption */
    .stCaption {
        color: rgba(255,255,255,0.4) !important;
        font-weight: 400 !important;
    }
    
    /* Info/Alert */
    .stAlert {
        background: rgba(255,255,255,0.03) !important;
        border-color: rgba(255,255,255,0.08) !important;
        color: rgba(255,255,255,0.7) !important;
    }
    
    /* Footer */
    .footer-text {
        text-align: center;
        padding: 2rem 0;
        color: rgba(255,255,255,0.25);
        font-size: 0.7rem;
        font-weight: 400;
    }
    
    /* Columns */
    div[data-testid="column"] {
        padding: 0 0.5rem !important;
    }
</style>
""", unsafe_allow_html=True)

# App Header
st.markdown("""
<div class="app-header">
    <div class="app-logo">
        <span class="app-logo-icon">⚡</span>
        <span class="app-logo-text">Multimodal AI</span>
        <span class="app-logo-badge">Beta</span>
    </div>
</div>
""", unsafe_allow_html=True)

# Initialize Session State
if "response" not in st.session_state:
    st.session_state.response = None

# Main Content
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
    
    # Active Modalities
    active = []
    if user_query.strip(): active.append("Text")
    if uploaded_image: active.append("Image")
    if uploaded_audio or recorded_audio: active.append("Audio")
    if uploaded_video: active.append("Video")
    
    if active:
        st.markdown(f"""
        <div class="active-inputs">
            <span class="active-inputs-label">✓ Using:</span>
            <span class="input-chip">{" + ".join(active)}</span>
        </div>
        """, unsafe_allow_html=True)
    
    # Process Button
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
    
    # Response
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
    st.markdown("""
    <div class="card">
        <div class="card-title">💡 Tips</div>
        <p>Combine text + image for visual Q&A, or ask about your uploads.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="card">
        <div class="card-title">📋 Formats</div>
        <p><strong>Images:</strong> JPG, PNG<br><strong>Audio:</strong> WAV, MP3<br><strong>Video:</strong> MP4, MOV</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="footer-text">Powered by BLIP · Whisper · Gemini</div>', unsafe_allow_html=True)
