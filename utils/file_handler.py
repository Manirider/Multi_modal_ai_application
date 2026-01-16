import os
import uuid
import shutil
import tempfile
from pathlib import Path
from typing import Optional, Tuple, BinaryIO
from contextlib import contextmanager

from utils.exceptions import (
    FileNotFoundError,
    FileTooLargeError,
    UnsupportedFormatError
)

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
AUDIO_EXTENSIONS = {".wav", ".mp3", ".m4a", ".flac", ".ogg"}

MAX_IMAGE_SIZE_MB = 20
MAX_AUDIO_SIZE_MB = 50

TEMP_DIR = Path(tempfile.gettempdir()) / "multimodal_ai"

def ensure_temp_dir() -> Path:
    
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    return TEMP_DIR

def get_file_size_mb(file_path: str) -> float:
    
    return os.path.getsize(file_path) / (1024 * 1024)

def get_file_extension(file_path: str) -> str:
    
    return Path(file_path).suffix.lower()

def validate_file_exists(file_path: str) -> None:
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)

def validate_image_file(file_path: str) -> str:
    
    validate_file_exists(file_path)
    
    ext = get_file_extension(file_path)
    if ext not in IMAGE_EXTENSIONS:
        raise UnsupportedFormatError("image", list(IMAGE_EXTENSIONS))
    
    size_mb = get_file_size_mb(file_path)
    if size_mb > MAX_IMAGE_SIZE_MB:
        raise FileTooLargeError(file_path, size_mb, MAX_IMAGE_SIZE_MB)
    
    return file_path

def validate_audio_file(file_path: str) -> str:
    
    validate_file_exists(file_path)
    
    ext = get_file_extension(file_path)
    if ext not in AUDIO_EXTENSIONS:
        raise UnsupportedFormatError("audio", list(AUDIO_EXTENSIONS))
    
    size_mb = get_file_size_mb(file_path)
    if size_mb > MAX_AUDIO_SIZE_MB:
        raise FileTooLargeError(file_path, size_mb, MAX_AUDIO_SIZE_MB)
    
    return file_path

def generate_temp_filename(extension: str) -> str:
    
    ensure_temp_dir()
    filename = f"{uuid.uuid4().hex}{extension}"
    return str(TEMP_DIR / filename)

@contextmanager
def temp_file(extension: str):
    
    temp_path = generate_temp_filename(extension)
    try:
        yield temp_path
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

def save_upload_file(upload_file: BinaryIO, filename: str) -> str:
    
    ensure_temp_dir()
    ext = get_file_extension(filename)
    temp_path = generate_temp_filename(ext)
    
    with open(temp_path, "wb") as f:
        shutil.copyfileobj(upload_file, f)
    
    return temp_path

def cleanup_temp_files(max_age_hours: int = 24) -> int:
    
    import time
    
    if not TEMP_DIR.exists():
        return 0
    
    deleted = 0
    current_time = time.time()
    max_age_seconds = max_age_hours * 3600
    
    for file_path in TEMP_DIR.iterdir():
        if file_path.is_file():
            file_age = current_time - file_path.stat().st_mtime
            if file_age > max_age_seconds:
                file_path.unlink()
                deleted += 1
    
    return deleted

def get_mime_type(file_path: str) -> str:
    
    ext = get_file_extension(file_path)
    
    mime_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp",
        ".bmp": "image/bmp",
        ".wav": "audio/wav",
        ".mp3": "audio/mpeg",
        ".m4a": "audio/mp4",
        ".flac": "audio/flac",
        ".ogg": "audio/ogg",
    }
    
    return mime_types.get(ext, "application/octet-stream")
