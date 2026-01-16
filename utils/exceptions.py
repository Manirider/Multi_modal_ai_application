from enum import Enum
from typing import Optional, Dict, Any

class ErrorCode(Enum):
    
    INVALID_INPUT = "E001"
    UNSUPPORTED_FORMAT = "E002"
    FILE_NOT_FOUND = "E003"
    FILE_TOO_LARGE = "E004"
    MODEL_ERROR = "E005"
    API_ERROR = "E006"
    TRANSCRIPTION_ERROR = "E007"
    IMAGE_PROCESSING_ERROR = "E008"
    FUSION_ERROR = "E009"
    TTS_ERROR = "E010"
    CONFIGURATION_ERROR = "E011"
    RATE_LIMIT_ERROR = "E012"

class MultimodalError(Exception):
    
    
    def __init__(
        self, 
        message: str, 
        error_code: ErrorCode,
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)
    
    def to_dict(self) -> Dict[str, Any]:
        
        return {
            "error": True,
            "code": self.error_code.value,
            "message": self.message,
            "details": self.details
        }

class ValidationError(MultimodalError):
    
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, ErrorCode.INVALID_INPUT, details)

class UnsupportedFormatError(MultimodalError):
    
    
    def __init__(self, file_type: str, supported_formats: list):
        message = f"Unsupported {file_type} format. Supported formats: {', '.join(supported_formats)}"
        super().__init__(
            message, 
            ErrorCode.UNSUPPORTED_FORMAT,
            {"file_type": file_type, "supported_formats": supported_formats}
        )

class FileNotFoundError(MultimodalError):
    
    
    def __init__(self, file_path: str):
        super().__init__(
            f"File not found: {file_path}",
            ErrorCode.FILE_NOT_FOUND,
            {"file_path": file_path}
        )

class FileTooLargeError(MultimodalError):
    
    
    def __init__(self, file_path: str, size_mb: float, max_size_mb: float):
        super().__init__(
            f"File too large: {size_mb:.2f}MB (max: {max_size_mb}MB)",
            ErrorCode.FILE_TOO_LARGE,
            {"file_path": file_path, "size_mb": size_mb, "max_size_mb": max_size_mb}
        )

class ModelError(MultimodalError):
    
    
    def __init__(self, model_name: str, operation: str, original_error: str):
        super().__init__(
            f"Model '{model_name}' failed during {operation}: {original_error}",
            ErrorCode.MODEL_ERROR,
            {"model_name": model_name, "operation": operation}
        )

class APIError(MultimodalError):
    
    
    def __init__(self, api_name: str, status_code: Optional[int], message: str):
        super().__init__(
            f"API error from {api_name}: {message}",
            ErrorCode.API_ERROR,
            {"api_name": api_name, "status_code": status_code}
        )

class RateLimitError(MultimodalError):
    
    
    def __init__(self, api_name: str, retry_after: Optional[int] = None):
        message = f"Rate limit exceeded for {api_name}"
        if retry_after:
            message += f". Retry after {retry_after} seconds"
        super().__init__(
            message,
            ErrorCode.RATE_LIMIT_ERROR,
            {"api_name": api_name, "retry_after": retry_after}
        )

class TranscriptionError(MultimodalError):
    
    
    def __init__(self, reason: str, audio_path: Optional[str] = None):
        super().__init__(
            f"Audio transcription failed: {reason}",
            ErrorCode.TRANSCRIPTION_ERROR,
            {"audio_path": audio_path}
        )

class ImageProcessingError(MultimodalError):
    
    
    def __init__(self, reason: str, image_path: Optional[str] = None):
        super().__init__(
            f"Image processing failed: {reason}",
            ErrorCode.IMAGE_PROCESSING_ERROR,
            {"image_path": image_path}
        )

class FusionError(MultimodalError):
    
    
    def __init__(self, reason: str):
        super().__init__(
            f"Context fusion failed: {reason}",
            ErrorCode.FUSION_ERROR
        )

class TTSError(MultimodalError):
    
    
    def __init__(self, reason: str):
        super().__init__(
            f"Text-to-speech generation failed: {reason}",
            ErrorCode.TTS_ERROR
        )

class ConfigurationError(MultimodalError):
    
    
    def __init__(self, config_key: str, reason: str):
        super().__init__(
            f"Configuration error for '{config_key}': {reason}",
            ErrorCode.CONFIGURATION_ERROR,
            {"config_key": config_key}
        )
