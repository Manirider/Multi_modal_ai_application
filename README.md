# Multimodal AI Application

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=flat-square&logo=python)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688?style=flat-square&logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-1.24%2B-FF4B4B?style=flat-square&logo=streamlit)

A production-grade multimodal AI application that processes **text**, **images**, **audio**, and **video** inputs to generate contextually aware responses using state-of-the-art AI models.

![Multimodal AI Studio](docs_screenshot.png)

---

## ✨ Features

| Capability | Technology | Description |
|------------|------------|-------------|
| **Vision** | BLIP-2 | Image captioning and scene analysis |
| **Audio** | Whisper | Speech-to-text with 99+ language support |
| **Video** | Frame Analysis | Extract and analyze key frames with audio |
| **LLM** | Gemini / Ollama | Multimodal reasoning and response generation |
| **API** | FastAPI | RESTful endpoints with auto-documentation |
| **UI** | Streamlit | Professional dark theme interface |

---

## 📋 Supported Modality Combinations

| # | Combination | Example Use Case |
|---|-------------|------------------|
| 1 | Text only | General questions, instructions |
| 2 | Image only | Scene description, object detection |
| 3 | Audio only | Transcription, voice commands |
| 4 | Text + Image | Visual Q&A with context |
| 5 | Text + Audio | Voice query with text context |
| 6 | Image + Audio | Spoken question about an image |
| 7 | All modalities | Full multimodal reasoning |

---

## 🚀 Quick Start

### 1. Clone and Setup

```bash
git clone https://github.com/yourusername/multimodal-ai-app.git
cd multimodal-ai-app

# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\Activate.ps1

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

**Required:**
- `GOOGLE_API_KEY` - For Gemini LLM (get from [Google AI Studio](https://makersuite.google.com/app/apikey))

**Optional:**
- `OPENAI_API_KEY` - For GPT-4 alternative
- `LLM_PROVIDER` - Set to `ollama` for free local LLM

### 3. Start the Application

```bash
# Terminal 1: Start API Backend
python -m uvicorn app:app --port 8000 --reload

# Terminal 2: Start Frontend UI
python -m streamlit run frontend/app_pro.py --server.port 8502
```

### 4. Access the Application

| Service | URL |
|---------|-----|
| **Frontend UI** | http://localhost:8502 |
| **API Documentation** | http://localhost:8000/docs |
| **Health Check** | http://localhost:8000/api/health |

---

## 💻 CLI Usage

```bash
# Text query
python main.py --text "Explain quantum computing"

# Image + Text
python main.py --image samples/demo_image.png --text "What's in this image?"

# Audio transcription
python main.py --audio samples/demo_audio.wav

# Full multimodal with audio response
python main.py --image photo.jpg --audio question.wav --text "Describe this" --speak
```

---

## 📁 Project Structure

```
multimodal-ai-app/
├── api/                    # REST API layer
│   ├── models.py          # Pydantic request/response models
│   └── routes.py          # FastAPI route handlers
├── audio/                  # Audio processing
│   ├── stt.py             # Speech-to-text (Whisper)
│   └── tts.py             # Text-to-speech (optional)
├── frontend/               # Streamlit UI
│   ├── app_pro.py         # Professional dark theme
│   └── gui.py             # Standard interface
├── fusion/                 # Multimodal fusion
│   └── context_fusion.py  # Context combination engine
├── llm/                    # LLM integration
│   ├── gemini_llm.py      # Google Gemini
│   └── prompt_builder.py  # Prompt engineering
├── video/                  # Video processing
│   └── processor.py       # Frame extraction & analysis
├── vision/                 # Vision processing
│   └── image_processor.py # BLIP image captioning
├── samples/                # Demo files
├── tests/                  # Test suite
├── app.py                  # FastAPI application
├── main.py                 # CLI entry point
└── demo.py                 # Demo script
```

---

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check and model status |
| `/api/process` | POST | Full multimodal processing |
| `/api/transcribe` | POST | Audio transcription only |
| `/api/caption` | POST | Image captioning only |
| `/api/tts` | POST | Text-to-speech (optional) |

### Example Request

```bash
curl -X POST "http://localhost:8000/api/process" \
  -F "text=What do you see?" \
  -F "image=@photo.jpg"
```

### Example Response

```json
{
  "success": true,
  "response": "The image shows a golden retriever sitting in a grassy field...",
  "modalities_processed": ["text", "image"],
  "image_analysis": "a golden retriever sitting in grass"
}
```

---

## ⚙️ Configuration

Configure via `.env` file:

```env
# LLM Provider: "gemini", "openai", or "ollama"
LLM_PROVIDER=gemini
GOOGLE_API_KEY=your_key_here

# Model settings
WHISPER_MODEL=base
VISION_MODEL=Salesforce/blip-image-captioning-large

# Features
ENABLE_TTS=false
DEBUG=false
```

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Test specific module
pytest tests/test_all.py -v
```

---

## ⚠️ Error Handling

The application handles errors gracefully:

| Error Type | Handling |
|------------|----------|
| Unsupported formats | Clear error messages with supported types |
| Missing API keys | Configuration validation at startup |
| Model failures | Retry logic with exponential backoff |
| Rate limits | Automatic throttling and fallback |
| Network issues | Timeout handling with user feedback |

---

## 📊 Performance

| Component | Performance |
|-----------|-------------|
| Image captioning | 1.5-3s (GPU) / 5-10s (CPU) |
| Audio transcription | ~1x realtime |
| LLM response | 3-8s depending on context |
| Total pipeline | 5-15s for full multimodal |

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

---

## 👤 Author

**Manikanta Suryasai Sunkara**  
AI and ML Engineer | Full-Stack Developer

---

## 🙏 Acknowledgments

- [Hugging Face](https://huggingface.co/) - BLIP model
- [OpenAI](https://openai.com/) - Whisper model
- [Google](https://ai.google.dev/) - Gemini API
- [FastAPI](https://fastapi.tiangolo.com/) - Web framework
- [Streamlit](https://streamlit.io/) - Frontend framework
