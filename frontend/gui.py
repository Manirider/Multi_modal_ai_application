"""
Multimodal AI Application - Professional Dark Theme UI

A modern, production-grade interface for multimodal AI processing.
"""

import streamlit as st
import requests
import os
from datetime import datetime

# Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")

# Page Configuration
st.set_page_config(
    page_title="Multimodal AI Studio",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional Dark Theme CSS
st.markdown("""
<style>
    /* Main Background */
    .stApp {
        background: linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 50%, #16213e 100%);
    }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d0d15 0%, #1a1a2e 100%);
        border-right: 1px solid rgba(99, 102, 241, 0.2);
    }
    
    /* Headers */
    h1, h2, h3 {
        background: linear-gradient(90deg, #818cf8, #c084fc, #f472b6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 700;
    }
    
    /* Cards */
    .glass-card {
        background: rgba(30, 30, 50, 0.7);
        backdrop-filter: blur(20px);
        border-radius: 16px;
        border: 1px solid rgba(99, 102, 241, 0.3);
        padding: 24px;
        margin: 12px 0;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    }
    
    /* Input Fields */
    .stTextArea textarea, .stTextInput input {
        background: rgba(20, 20, 35, 0.8) !important;
        border: 1px solid rgba(99, 102, 241, 0.4) !important;
        border-radius: 12px !important;
        color: #e0e0e0 !important;
        font-size: 15px !important;
    }
    
    .stTextArea textarea:focus, .stTextInput input:focus {
        border-color: #818cf8 !important;
        box-shadow: 0 0 20px rgba(129, 140, 248, 0.3) !important;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 14px 28px;
        font-weight: 600;
        font-size: 16px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(99, 102, 241, 0.5);
    }
    
    /* File Uploader */
    [data-testid="stFileUploader"] {
        background: rgba(20, 20, 35, 0.6);
        border: 2px dashed rgba(99, 102, 241, 0.4);
        border-radius: 12px;
        padding: 20px;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(20, 20, 35, 0.5);
        border-radius: 12px;
        padding: 4px;
        gap: 4px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 8px;
        color: #a0a0a0;
        font-weight: 500;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        color: white !important;
    }
    
    /* Chat Messages */
    [data-testid="stChatMessage"] {
        background: rgba(30, 30, 50, 0.6);
        border-radius: 16px;
        border: 1px solid rgba(99, 102, 241, 0.2);
        padding: 16px;
        margin: 8px 0;
    }
    
    /* Status Box */
    [data-testid="stStatus"] {
        background: rgba(20, 20, 35, 0.8);
        border: 1px solid rgba(99, 102, 241, 0.3);
        border-radius: 12px;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: rgba(30, 30, 50, 0.6);
        border-radius: 8px;
    }
    
    /* Metrics */
    [data-testid="stMetric"] {
        background: rgba(30, 30, 50, 0.6);
        border-radius: 12px;
        padding: 16px;
        border: 1px solid rgba(99, 102, 241, 0.2);
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(20, 20, 35, 0.5);
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        border-radius: 4px;
    }
    
    /* Animations */
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }
    
    .processing {
        animation: pulse 1.5s infinite;
    }
    
    /* Badge */
    .badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        margin: 2px;
    }
    
    .badge-vision { background: rgba(34, 197, 94, 0.2); color: #22c55e; border: 1px solid #22c55e; }
    .badge-audio { background: rgba(59, 130, 246, 0.2); color: #3b82f6; border: 1px solid #3b82f6; }
    .badge-video { background: rgba(249, 115, 22, 0.2); color: #f97316; border: 1px solid #f97316; }
    .badge-text { background: rgba(168, 85, 247, 0.2); color: #a855f7; border: 1px solid #a855f7; }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 20px 0;">
        <div style="font-size: 48px; margin-bottom: 10px;">⚡</div>
        <h2 style="margin: 0; font-size: 24px;">Multimodal AI</h2>
        <p style="color: #888; font-size: 14px; margin-top: 5px;">Studio v2.0</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Settings
    st.markdown("### ⚙️ Settings")
    enable_tts = st.toggle("🔊 Audio Response", value=False, help="Generate spoken response")
    
    st.markdown("---")
    
    # Capabilities
    st.markdown("### 🎯 Capabilities")
    st.markdown("""
    <div class="glass-card" style="padding: 16px;">
        <div style="margin-bottom: 12px;">
            <span class="badge badge-vision">🖼️ Vision</span>
            <span style="color: #888; font-size: 13px;"> BLIP Captioning</span>
        </div>
        <div style="margin-bottom: 12px;">
            <span class="badge badge-audio">🎙️ Audio</span>
            <span style="color: #888; font-size: 13px;"> Whisper STT</span>
        </div>
        <div style="margin-bottom: 12px;">
            <span class="badge badge-video">🎥 Video</span>
            <span style="color: #888; font-size: 13px;"> Frame Analysis</span>
        </div>
        <div>
            <span class="badge badge-text">🧠 LLM</span>
            <span style="color: #888; font-size: 13px;"> Ollama (Local)</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Status
    st.markdown("### 📊 System Status")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("API", "Online", delta="✓")
    with col2:
        st.metric("LLM", "Ollama", delta="Free")
    
    st.markdown("---")
    st.caption(f"© 2026 | Last updated: {datetime.now().strftime('%H:%M')}")

# Main Content
st.markdown("""
<div style="text-align: center; padding: 40px 0 30px 0;">
    <h1 style="font-size: 42px; margin-bottom: 10px;">🤖 Multimodal AI Studio</h1>
    <p style="color: #888; font-size: 18px; max-width: 600px; margin: 0 auto;">
        Process <strong style="color: #818cf8;">text</strong>, 
        <strong style="color: #22c55e;">images</strong>, 
        <strong style="color: #3b82f6;">audio</strong>, and 
        <strong style="color: #f97316;">video</strong> 
        with intelligent AI fusion
    </p>
</div>
""", unsafe_allow_html=True)

# Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar="🧑‍💻" if message["role"] == "user" else "🤖"):
        st.markdown(message["content"])
        if message.get("audio"):
            st.audio(message["audio"])

# Input Section
st.markdown("---")

col_main, col_media = st.columns([3, 2])

with col_main:
    st.markdown("### 💬 Your Query")
    text_input = st.text_area(
        "Enter your question or prompt",
        placeholder="Ask anything about your uploaded media or just have a conversation...",
        height=120,
        label_visibility="collapsed"
    )

with col_media:
    st.markdown("### 📎 Attachments")
    tab_img, tab_aud, tab_vid = st.tabs(["🖼️ Image", "🎙️ Audio", "🎥 Video"])
    
    with tab_img:
        uploaded_image = st.file_uploader(
            "Drop image here",
            type=["jpg", "png", "jpeg", "webp"],
            key="img_upload",
            label_visibility="collapsed"
        )
        if uploaded_image:
            st.image(uploaded_image, caption="Preview", use_container_width=True)
    
    with tab_aud:
        uploaded_audio = st.file_uploader(
            "Drop audio here",
            type=["wav", "mp3", "m4a", "ogg"],
            key="aud_upload",
            label_visibility="collapsed"
        )
        st.markdown("**Or record live:**")
        recorded_audio = st.audio_input("🎤 Record", label_visibility="collapsed")
        
    with tab_vid:
        uploaded_video = st.file_uploader(
            "Drop video here",
            type=["mp4", "mov", "avi", "webm"],
            key="vid_upload",
            label_visibility="collapsed"
        )
        if uploaded_video:
            st.video(uploaded_video)

# Process Button
st.markdown("")
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    submit_btn = st.button(
        "⚡ Process with AI",
        type="primary",
        use_container_width=True
    )

# Processing Logic
if submit_btn:
    if not any([text_input, uploaded_image, uploaded_audio, recorded_audio, uploaded_video]):
        st.error("⚠️ Please provide at least one input (text, image, audio, or video)")
    else:
        # Show user message
        with st.chat_message("user", avatar="🧑‍💻"):
            if text_input:
                st.markdown(text_input)
            
            cols = st.columns(3)
            if uploaded_image:
                with cols[0]:
                    st.image(uploaded_image, caption="📷 Image", width=200)
            if uploaded_audio or recorded_audio:
                with cols[1]:
                    st.audio(uploaded_audio or recorded_audio)
                    st.caption("🎙️ Audio")
            if uploaded_video:
                with cols[2]:
                    st.video(uploaded_video)
                    st.caption("🎥 Video")

        # Prepare request
        files = []
        data = {"enable_tts": str(enable_tts).lower()}
        
        if text_input:
            data["text"] = text_input
            
        if uploaded_image:
            files.append(("image", (uploaded_image.name, uploaded_image.getvalue(), uploaded_image.type)))
            
        if uploaded_audio:
            files.append(("audio", (uploaded_audio.name, uploaded_audio.getvalue(), uploaded_audio.type)))
        elif recorded_audio:
            files.append(("audio", ("recording.wav", recorded_audio.getvalue(), "audio/wav")))
             
        if uploaded_video:
            files.append(("video", (uploaded_video.name, uploaded_video.getvalue(), uploaded_video.type)))

        # Send request and show response
        with st.chat_message("assistant", avatar="🤖"):
            with st.status("🔄 Processing your request...", expanded=True) as status:
                try:
                    st.write("📡 Connecting to AI backend...")
                    response = requests.post(f"{API_URL}/api/process", data=data, files=files, timeout=120)
                    
                    if response.status_code == 200:
                        result = response.json()
                        st.write("✅ Analysis complete!")
                        status.update(label="✨ Response Ready", state="complete", expanded=False)
                        
                        # Main response
                        st.markdown(result.get("response", "No response generated"))
                        
                        # Analysis details
                        with st.expander("📊 Analysis Details", expanded=False):
                            if result.get("image_analysis"):
                                st.info(f"**🖼️ Vision Analysis:** {result['image_analysis']}")
                            if result.get("audio_transcription"):
                                st.info(f"**🎙️ Transcription:** {result['audio_transcription']}")
                            if result.get("modalities_processed"):
                                st.success(f"**Modalities:** {', '.join(result['modalities_processed'])}")

                        # Audio playback
                        if result.get("audio_response_path") and os.path.exists(result["audio_response_path"]):
                            st.audio(result["audio_response_path"], autoplay=True)
                            
                        # Update history
                        st.session_state.messages.append({"role": "user", "content": text_input or "[Media upload]"})
                        st.session_state.messages.append({
                            "role": "assistant", 
                            "content": result.get("response", ""),
                            "audio": result.get("audio_response_path")
                        })
                        
                    else:
                        status.update(label="❌ Error", state="error")
                        st.error(f"API Error: {response.status_code} - {response.text}")
                        
                except requests.exceptions.Timeout:
                    status.update(label="⏱️ Timeout", state="error")
                    st.error("Request timed out. The AI is processing a complex request. Please try again.")
                except requests.exceptions.ConnectionError:
                    status.update(label="🔌 Connection Failed", state="error")
                    st.error("Cannot connect to API. Make sure the backend is running: `python -m uvicorn app:app --port 8000`")
                except Exception as e:
                    status.update(label="❌ Error", state="error")
                    st.error(f"Error: {str(e)}")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 20px; color: #666;">
    <p>Built with ❤️ using <strong>Streamlit</strong> • Powered by <strong>Ollama</strong> (Free & Unlimited)</p>
</div>
""", unsafe_allow_html=True)
