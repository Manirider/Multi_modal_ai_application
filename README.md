# Multimodal AI Application

A production-grade multimodal AI application that processes **text**, **images**, **audio**, and **video** inputs to generate contextually aware responses using local AI models.

![Multimodal AI Studio](docs_screenshot.png)

## Features

| Capability | Technology | Description |
|------------|------------|-------------|
| **Vision** | BLIP | Image captioning and analysis |
|**Audio** | Whisper | Speech-to-text transcription |
| **Video** | Frame Analysis | Video understanding with audio extraction |
| **LLM** | Ollama (Local) | Free, unlimited AI reasoning |
| **API** | FastAPI | RESTful endpoints with auto-docs |
| **UI** | Streamlit | Professional dark theme interface |

## Quick Start

### 1. Setup Environment

```bash
# Clone repository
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

### 2. Install Ollama (Free Local LLM)

```bash
# Windows (via winget)
winget install Ollama.Ollama

# Pull a model
ollama pull phi3
```

### 3. Start the Application

```bash
# Terminal 1: Start API Backend
python -m uvicorn app:app --port 8000

# Terminal 2: Start Frontend UI
python -m streamlit run frontend/gui.py
```

### 4. Access the Application

| Service | URL |
|---------|-----|
| **Frontend UI** | http://localhost:8501 |
| **API Documentation** | http://localhost:8000/docs |
| **Health Check** | http://localhost:8000/api/health |

## CLI Usage

```bash
# Text query
python main.py --text "Explain quantum computing"

# Image + Text
python main.py --image samples/demo_image.jpg --text "What's in this image?"

# Audio transcription
python main.py --audio samples/demo_audio.wav

# Full multimodal with audio response
python main.py --image photo.jpg --audio question.wav --text "Describe this" --speak
```

## Demo Script

```bash
# Run all demos
python demo.py --mode all

# Interactive mode
python demo.py --mode interactive
```

## Project Structure

```
multimodal-ai-app/
├── api/                    # REST API layer
│   ├── models.py          # Pydantic request/response models
│   └── routes.py          # FastAPI route handlers
├── audio/                  # Audio processing
│   ├── stt.py             # Speech-to-text (Whisper)
│   └── tts.py             # Text-to-speech (optional)
├── frontend/               # Streamlit UI
│   └── gui.py             # Professional dark theme interface
├── fusion/                 # Multimodal fusion
│   └── context_fusion.py  # Context combination engine
├── llm/                    # LLM integration
│   ├── ollama_llm.py      # Ollama (local, free)
│   ├── gemini_llm.py      # Google Gemini
│   └── prompt_builder.py  # Prompt engineering
├── video/                  # Video processing
│   └── processor.py       # Frame extraction & analysis
├── vision/                 # Vision processing
│   └── image_processor.py # BLIP image captioning
├── samples/                # Demo files
│   ├── demo_image.jpg     # Sample image
│   └── demo_audio.wav     # Sample audio
├── app.py                  # FastAPI application
├── main.py                 # CLI entry point
├── demo.py                 # Demo script
└── requirements.txt        # Dependencies
```

## Configuration

Configure via `.env` file:

```env
# LLM Provider: "ollama" (free), "gemini", or "openai"
LLM_PROVIDER=ollama
OLLAMA_MODEL=phi3

# Optional API keys (if using cloud LLMs)
GOOGLE_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here

# Features
ENABLE_TTS=false
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check and status |
| `/api/process` | POST | Full multimodal processing |
| `/api/transcribe` | POST | Audio transcription only |
| `/api/caption` | POST | Image captioning only |

### Example Request

```bash
curl -X POST "http://localhost:8000/api/process" \
  -F "text=What do you see?" \
  -F "image=@photo.jpg"
```

## Screenshots

### Professional Dark Theme UI
The application features a modern dark theme with:
- Glassmorphism effects
- Gradient accents
- Color-coded capability badges
- Responsive design

## Supported Input Combinations

| Combination | Use Case |
|-------------|----------|
| Text | Direct questions, instructions |
| Image | Visual analysis, scene understanding |
| Audio | Voice commands, spoken questions |
| Video | Video understanding with audio |
| Text + Image | Visual Q&A with context |
| All Modalities | Full multimodal reasoning |

## Error Handling

- **Unsupported formats**: Clear error messages
- **Missing API keys**: Configuration validation
- **Model failures**: Retry logic with backoff
- **Rate limits**: Automatic throttling (cloud LLMs)

## Requirements

- Python 3.9+
- Ollama (for local LLM)
- GPU recommended for Whisper/BLIP

## Contributing

Contributions are welcome! Please read our contributing guidelines.

##  License

MIT License - see LICENSE file for details.

## Author

**MANIKANTA SURYASAI**  
AI and ML Engineer | Developer
