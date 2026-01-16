import logging
from typing import Optional, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)

class SpeechToText:
 
    
    AVAILABLE_MODELS = ["tiny", "base", "small", "medium", "large"]
    
    def __init__(self, model_size: str = "base"):
        
        if model_size not in self.AVAILABLE_MODELS:
            raise ValueError(f"Invalid model size. Choose from: {self.AVAILABLE_MODELS}")
        
        self.model_size = model_size
        self._model = None
    
    def _load_model(self) -> None:
        
        if self._model is None:
            
            import os
            try:
                import imageio_ffmpeg
                ffmpeg_dir = os.path.dirname(imageio_ffmpeg.get_ffmpeg_exe())
                os.environ['PATH'] = ffmpeg_dir + os.pathsep + os.environ.get('PATH', '')
                logger.info(f"Added ffmpeg to PATH: {ffmpeg_dir}")
            except ImportError:
                logger.warning("imageio-ffmpeg not found, relying on system ffmpeg")
            
            import whisper
            
            logger.info(f"Loading Whisper model: {self.model_size}")
            self._model = whisper.load_model(self.model_size)
            logger.info("Whisper model loaded successfully")
    
    def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = None,
        include_timestamps: bool = False
    ) -> Dict[str, Any]:
        from utils.exceptions import TranscriptionError
        
        try:
            self._load_model()
            
            logger.info(f"Transcribing audio: {Path(audio_path).name}")
            
            transcribe_options = {
                "fp16": False,
                "verbose": False
            }
            
            if language:
                transcribe_options["language"] = language
            
            if include_timestamps:
                transcribe_options["word_timestamps"] = True
            
            result = self._model.transcribe(audio_path, **transcribe_options)
            
            transcription = {
                "text": result["text"].strip(),
                "language": result.get("language", "unknown"),
                "segments": []
            }
            
            if include_timestamps and "segments" in result:
                transcription["segments"] = [
                    {
                        "start": seg["start"],
                        "end": seg["end"],
                        "text": seg["text"].strip()
                    }
                    for seg in result["segments"]
                ]
            
            logger.info(f"Transcription complete: {len(transcription['text'])} characters")
            return transcription
            
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            raise TranscriptionError(str(e), audio_path)
    
    def detect_language(self, audio_path: str) -> Dict[str, Any]:
        
        from utils.exceptions import TranscriptionError
        
        try:
            self._load_model()
            import whisper
            
            audio = whisper.load_audio(audio_path)
            audio = whisper.pad_or_trim(audio)
            
            mel = whisper.log_mel_spectrogram(audio).to(self._model.device)
            
            _, probs = self._model.detect_language(mel)
            
            detected_lang = max(probs, key=probs.get)
            confidence = probs[detected_lang]
            
            return {
                "language": detected_lang,
                "confidence": float(confidence),
                "all_probabilities": {k: float(v) for k, v in 
                                      sorted(probs.items(), key=lambda x: -x[1])[:5]}
            }
            
        except Exception as e:
            logger.error(f"Language detection failed: {e}")
            raise TranscriptionError(f"Language detection failed: {e}", audio_path)
    
    def unload_model(self) -> None:
        
        if self._model is not None:
            del self._model
            self._model = None
            
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            
            logger.info("Whisper model unloaded from memory")

_stt_instance: Optional[SpeechToText] = None

def get_stt_processor(model_size: str = "base") -> SpeechToText:
    
    global _stt_instance
    if _stt_instance is None or _stt_instance.model_size != model_size:
        _stt_instance = SpeechToText(model_size)
    return _stt_instance

def transcribe_audio(
    audio_path: str,
    language: Optional[str] = None,
    include_timestamps: bool = False
) -> str:
    
    processor = get_stt_processor()
    result = processor.transcribe(audio_path, language, include_timestamps)
    return result["text"]
