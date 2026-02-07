import streamlit as st
import requests
import os
from datetime import datetime

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Multimodal AI Studio",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown(, unsafe_allow_html=True)

with st.sidebar:
    st.markdown(, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("### ⚙️ Settings")
    enable_tts = st.toggle("🔊 Audio Response", value=False, help="Generate spoken response")
    
    st.markdown("---")
    
    st.markdown("### 🎯 Capabilities")
    st.markdown(, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("### 📊 System Status")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("API", "Online", delta="✓")
    with col2:
        st.metric("LLM", "Ollama", delta="Free")
    
    st.markdown("---")
    st.caption(f"© 2026 | Last updated: {datetime.now().strftime('%H:%M')}")

st.markdown(, unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar="🧑‍💻" if message["role"] == "user" else "🤖"):
        st.markdown(message["content"])
        if message.get("audio"):
            st.audio(message["audio"])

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

st.markdown("")
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    submit_btn = st.button(
        "⚡ Process with AI",
        type="primary",
        use_container_width=True
    )

if submit_btn:
    if not any([text_input, uploaded_image, uploaded_audio, recorded_audio, uploaded_video]):
        st.error("⚠️ Please provide at least one input (text, image, audio, or video)")
    else:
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

        with st.chat_message("assistant", avatar="🤖"):
            with st.status("🔄 Processing your request...", expanded=True) as status:
                try:
                    st.write("📡 Connecting to AI backend...")
                    response = requests.post(f"{API_URL}/api/process", data=data, files=files, timeout=120)
                    
                    if response.status_code == 200:
                        result = response.json()
                        st.write("✅ Analysis complete!")
                        status.update(label="✨ Response Ready", state="complete", expanded=False)
                        
                        st.markdown(result.get("response", "No response generated"))
                        
                        with st.expander("📊 Analysis Details", expanded=False):
                            if result.get("image_analysis"):
                                st.info(f"**🖼️ Vision Analysis:** {result['image_analysis']}")
                            if result.get("audio_transcription"):
                                st.info(f"**🎙️ Transcription:** {result['audio_transcription']}")
                            if result.get("modalities_processed"):
                                st.success(f"**Modalities:** {', '.join(result['modalities_processed'])}")

                        if result.get("audio_response_path") and os.path.exists(result["audio_response_path"]):
                            st.audio(result["audio_response_path"], autoplay=True)
                            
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

st.markdown("---")
st.markdown(, unsafe_allow_html=True)
