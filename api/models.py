from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator
from enum import Enum

class ModalityType(str, Enum):
    
    TEXT = "text"
    IMAGE = "image"
    AUDIO = "audio"

class ProcessRequest(BaseModel):
    
    
    text: Optional[str] = Field(
        None,
        description="Text input for processing",
        max_length=10000
    )
    generate_audio_response: bool = Field(
        False,
        description="Whether to generate TTS audio response"
    )
    
    class Config:
        schema_extra = {
            "example": {
                "text": "What do you see in this image?",
                "generate_audio_response": False
            }
        }

class ProcessResponse(BaseModel):
    
    
    success: bool = Field(..., description="Whether processing succeeded")
    response: Optional[str] = Field(None, description="Generated text response")
    modalities_processed: List[str] = Field(
        default_factory=list,
        description="List of modalities that were processed"
    )
    image_analysis: Optional[str] = Field(
        None,
        description="Image description from vision model"
    )
    audio_transcription: Optional[str] = Field(
        None,
        description="Transcribed text from audio"
    )
    audio_response_url: Optional[str] = Field(
        None,
        description="URL to download generated audio response"
    )
    error: Optional[Dict[str, Any]] = Field(
        None,
        description="Error details if processing failed"
    )
    
    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "response": "The image shows a beautiful sunset over the ocean...",
                "modalities_processed": ["text", "image"],
                "image_analysis": "A scenic sunset with orange and purple colors",
                "audio_transcription": None,
                "audio_response_url": None,
                "error": None
            }
        }

class HealthResponse(BaseModel):
    
    
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    models_loaded: Dict[str, bool] = Field(
        default_factory=dict,
        description="Status of loaded models"
    )

class ErrorResponse(BaseModel):
    
    
    error: bool = Field(True, description="Error indicator")
    code: str = Field(..., description="Error code")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(
        None,
        description="Additional error details"
    )
    
    class Config:
        schema_extra = {
            "example": {
                "error": True,
                "code": "E002",
                "message": "Unsupported image format. Supported formats: .jpg, .jpeg, .png",
                "details": {"file_type": "image", "supported_formats": [".jpg", ".jpeg", ".png"]}
            }
        }

class TranscribeRequest(BaseModel):
    
    
    language: Optional[str] = Field(
        None,
        description="Language code (e.g., 'en', 'es', 'fr')"
    )
    include_timestamps: bool = Field(
        False,
        description="Include word-level timestamps"
    )

class TranscribeResponse(BaseModel):
    
    
    success: bool = Field(..., description="Whether transcription succeeded")
    text: Optional[str] = Field(None, description="Transcribed text")
    language: Optional[str] = Field(None, description="Detected language")
    segments: Optional[List[Dict[str, Any]]] = Field(
        None,
        description="Timestamped segments if requested"
    )
    error: Optional[Dict[str, Any]] = Field(None, description="Error if failed")

class CaptionRequest(BaseModel):
    
    
    detailed: bool = Field(
        False,
        description="Generate detailed multi-perspective analysis"
    )

class CaptionResponse(BaseModel):
    
    
    success: bool = Field(..., description="Whether captioning succeeded")
    caption: Optional[str] = Field(None, description="Generated caption")
    descriptions: Optional[List[str]] = Field(
        None,
        description="Multiple descriptions if detailed analysis"
    )
    error: Optional[Dict[str, Any]] = Field(None, description="Error if failed")

class TTSRequest(BaseModel):
    
    
    text: str = Field(..., description="Text to convert to speech", max_length=5000)
    speed: float = Field(1.0, ge=0.5, le=2.0, description="Speech speed multiplier")

class TTSResponse(BaseModel):
    
    
    success: bool = Field(..., description="Whether TTS succeeded")
    audio_url: Optional[str] = Field(None, description="URL to download audio")
    error: Optional[Dict[str, Any]] = Field(None, description="Error if failed")
