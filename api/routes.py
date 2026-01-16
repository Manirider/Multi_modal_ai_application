import logging
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse

from api.models import (
    ProcessRequest, ProcessResponse,
    TranscribeRequest, TranscribeResponse,
    CaptionRequest, CaptionResponse,
    TTSRequest, TTSResponse,
    HealthResponse, ErrorResponse
)
from utils import save_upload_file, temp_file
from utils.exceptions import MultimodalError
from config import AppConfig

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        models_loaded={
            "vision": False,
            "whisper": False,
            "tts": False,
            "llm": True
        }
    )

@router.post(
    "/process",
    response_model=ProcessResponse,
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
    tags=["Multimodal"]
)
async def process_multimodal(
    text: Optional[str] = Form(None, description="Text input"),
    image: Optional[UploadFile] = File(None, description="Image file"),
    audio: Optional[UploadFile] = File(None, description="Audio file"),
    video: Optional[UploadFile] = File(None, description="Video file (MP4/AVI)"),
    generate_audio_response: bool = Form(False, description="Generate TTS response")
):
    
    from main import get_pipeline
    
    image_path = None
    audio_path = None
    
    try:
        if video:
            from video import get_video_processor
            from utils import temp_file
            
            video_path = save_upload_file(video.file, video.filename)
            
            try:
                processor = get_video_processor()
                video_result = processor.process_video(video_path)
                image_path = video_result["image_path"]
                audio_path = video_result["audio_path"]
            finally:
                import os
                if os.path.exists(video_path):
                    os.remove(video_path)

        if image:
            image_path = save_upload_file(image.file, image.filename)
        
        if audio:
            audio_path = save_upload_file(audio.file, audio.filename)
        
        if not any([text, image_path, audio_path]):
            raise HTTPException(
                status_code=400,
                detail="At least one input (text, image, audio, or video) is required"
            )
        
        pipeline = get_pipeline()
        result = pipeline.process(
            text=text,
            image_path=image_path,
            audio_path=audio_path,
            generate_audio_response=generate_audio_response
        )
        
        if "error" in result:
            return ProcessResponse(
                success=False,
                error=result["error"]
            )
        
        audio_url = None
        if result.get("audio_response_path"):
            audio_filename = Path(result["audio_response_path"]).name
            audio_url = f"/api/audio/{audio_filename}"
        
        return ProcessResponse(
            success=True,
            response=result["response"],
            modalities_processed=result["modalities_processed"],
            image_analysis=result.get("image_analysis"),
            audio_transcription=result.get("audio_transcription"),
            audio_response_url=audio_url
        )
        
    except MultimodalError as e:
        logger.error(f"Processing error: {e}")
        return ProcessResponse(success=False, error=e.to_dict())
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        import os
        if image_path and os.path.exists(image_path):
            os.remove(image_path)
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)

@router.post(
    "/transcribe",
    response_model=TranscribeResponse,
    tags=["Audio"]
)
async def transcribe_audio(
    audio: UploadFile = File(..., description="Audio file to transcribe"),
    language: Optional[str] = Form(None, description="Language code"),
    include_timestamps: bool = Form(False, description="Include timestamps")
):
    
    from audio import get_stt_processor
    
    audio_path = None
    
    try:
        audio_path = save_upload_file(audio.file, audio.filename)
        
        processor = get_stt_processor()
        result = processor.transcribe(
            audio_path,
            language=language,
            include_timestamps=include_timestamps
        )
        
        return TranscribeResponse(
            success=True,
            text=result["text"],
            language=result.get("language"),
            segments=result.get("segments") if include_timestamps else None
        )
        
    except MultimodalError as e:
        return TranscribeResponse(success=False, error=e.to_dict())
    except Exception as e:
        logger.error(f"Transcription error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        import os
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)

@router.post(
    "/caption",
    response_model=CaptionResponse,
    tags=["Vision"]
)
async def caption_image(
    image: UploadFile = File(..., description="Image file to caption"),
    detailed: bool = Form(False, description="Generate detailed analysis")
):
    
    from vision import get_image_processor
    
    image_path = None
    
    try:
        image_path = save_upload_file(image.file, image.filename)
        
        processor = get_image_processor()
        
        if detailed:
            result = processor.get_detailed_description(image_path)
            return CaptionResponse(
                success=True,
                caption=result["combined_description"],
                descriptions=result["descriptions"]
            )
        else:
            caption = processor.generate_caption(image_path)
            return CaptionResponse(success=True, caption=caption)
        
    except MultimodalError as e:
        return CaptionResponse(success=False, error=e.to_dict())
    except Exception as e:
        logger.error(f"Captioning error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        import os
        if image_path and os.path.exists(image_path):
            os.remove(image_path)

@router.post(
    "/tts",
    response_model=TTSResponse,
    tags=["Audio"]
)
async def text_to_speech(request: TTSRequest):
    
    from audio import get_tts_processor
    import uuid
    
    try:
        output_path = str(
            AppConfig.OUTPUT_DIR / f"tts_{uuid.uuid4().hex[:8]}.wav"
        )
        
        processor = get_tts_processor()
        processor.synthesize(request.text, output_path, speed=request.speed)
        
        audio_filename = Path(output_path).name
        
        return TTSResponse(
            success=True,
            audio_url=f"/api/audio/{audio_filename}"
        )
        
    except MultimodalError as e:
        return TTSResponse(success=False, error=e.to_dict())
    except Exception as e:
        logger.error(f"TTS error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/audio/{filename}", tags=["Audio"])
async def get_audio(filename: str):
    
    file_path = AppConfig.OUTPUT_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Audio file not found")
    
    return FileResponse(
        path=str(file_path),
        media_type="audio/wav",
        filename=filename
    )
