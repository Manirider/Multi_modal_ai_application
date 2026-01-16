import os
from typing import Optional

from utils.exceptions import ValidationError, UnsupportedFormatError
from utils.file_handler import (
    validate_image_file,
    validate_audio_file,
    IMAGE_EXTENSIONS,
    AUDIO_EXTENSIONS
)

def validate_text(text: Optional[str], required: bool = False) -> Optional[str]:
    
    if text is None:
        if required:
            raise ValidationError("Text input is required")
        return None
    
    if not isinstance(text, str):
        raise ValidationError(f"Text must be a string, got {type(text).__name__}")
    
    sanitized = text.strip()
    
    if not sanitized:
        if required:
            raise ValidationError("Text input cannot be empty")
        return None
    
    max_length = 10000
    if len(sanitized) > max_length:
        raise ValidationError(
            f"Text exceeds maximum length of {max_length} characters",
            {"length": len(sanitized), "max_length": max_length}
        )
    
    return sanitized

def validate_image(
    image_path: Optional[str], 
    required: bool = False
) -> Optional[str]:
    
    if image_path is None or (isinstance(image_path, str) and not image_path.strip()):
        if required:
            raise ValidationError("Image input is required")
        return None
    
    return validate_image_file(image_path)

def validate_audio(
    audio_path: Optional[str], 
    required: bool = False
) -> Optional[str]:
    
    if audio_path is None or (isinstance(audio_path, str) and not audio_path.strip()):
        if required:
            raise ValidationError("Audio input is required")
        return None
    
    return validate_audio_file(audio_path)

def validate_modality_combination(
    text: Optional[str] = None,
    image_path: Optional[str] = None,
    audio_path: Optional[str] = None
) -> tuple:
    
    validated_text = validate_text(text)
    validated_image = validate_image(image_path)
    validated_audio = validate_audio(audio_path)
    
    if not any([validated_text, validated_image, validated_audio]):
        raise ValidationError(
            "At least one input modality (text, image, or audio) is required"
        )
    
    return validated_text, validated_image, validated_audio

def get_active_modalities(
    text: Optional[str] = None,
    image_path: Optional[str] = None,
    audio_path: Optional[str] = None
) -> list:
    
    modalities = []
    if text:
        modalities.append("text")
    if image_path:
        modalities.append("image")
    if audio_path:
        modalities.append("audio")
    return modalities
