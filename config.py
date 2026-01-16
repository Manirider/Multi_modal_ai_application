import os
import logging
from typing import Optional
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")

class ModelConfig:
    
    
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "1024"))
    
    VISION_MODEL: str = os.getenv("VISION_MODEL", "Salesforce/blip-image-captioning-large")
    
    WHISPER_MODEL: str = os.getenv("WHISPER_MODEL", "base")
    
    TTS_MODEL: str = os.getenv("TTS_MODEL", "tts_models/en/ljspeech/tacotron2-DDC")

class AppConfig:
    
    
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    MAX_IMAGE_SIZE_MB: int = int(os.getenv("MAX_IMAGE_SIZE_MB", "20"))
    MAX_AUDIO_SIZE_MB: int = int(os.getenv("MAX_AUDIO_SIZE_MB", "50"))
    MAX_TEXT_LENGTH: int = int(os.getenv("MAX_TEXT_LENGTH", "10000"))
    
    MAX_CONTEXT_LENGTH: int = int(os.getenv("MAX_CONTEXT_LENGTH", "4000"))
    
    ENABLE_TTS: bool = os.getenv("ENABLE_TTS", "true").lower() == "true"
    
    TEMP_DIR: Path = Path(os.getenv("TEMP_DIR", os.path.join(os.getcwd(), "temp")))
    OUTPUT_DIR: Path = Path(os.getenv("OUTPUT_DIR", os.path.join(os.getcwd(), "output")))

class FeatureFlags:
    
    
    ENABLE_DETAILED_IMAGE_ANALYSIS: bool = os.getenv(
        "ENABLE_DETAILED_IMAGE_ANALYSIS", "false"
    ).lower() == "true"
    
    ENABLE_AUDIO_TIMESTAMPS: bool = os.getenv(
        "ENABLE_AUDIO_TIMESTAMPS", "false"
    ).lower() == "true"
    
    ENABLE_RESPONSE_STREAMING: bool = os.getenv(
        "ENABLE_RESPONSE_STREAMING", "false"
    ).lower() == "true"

def validate_config() -> list:
    
    warnings = []
    
    if not OPENAI_API_KEY or OPENAI_API_KEY == "your_key_here":
        warnings.append("OPENAI_API_KEY is not set or is using placeholder value")
    
    if ModelConfig.WHISPER_MODEL not in ["tiny", "base", "small", "medium", "large"]:
        warnings.append(f"Invalid WHISPER_MODEL: {ModelConfig.WHISPER_MODEL}")
    
    if not 0.0 <= ModelConfig.LLM_TEMPERATURE <= 2.0:
        warnings.append(f"LLM_TEMPERATURE should be between 0.0 and 2.0")
    
    return warnings

def ensure_directories():
    
    AppConfig.TEMP_DIR.mkdir(parents=True, exist_ok=True)
    AppConfig.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

if AppConfig.DEBUG:
    logging.getLogger().setLevel(logging.DEBUG)
