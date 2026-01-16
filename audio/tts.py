import logging
from typing import Optional
from pathlib import Path

logger = logging.getLogger(__name__)

class TextToSpeech:
    
    
    DEFAULT_MODEL = "tts_models/en/ljspeech/tacotron2-DDC"
    
    def __init__(self, model_name: Optional[str] = None):
        
        self.model_name = model_name or self.DEFAULT_MODEL
        self._tts = None
    
    def _load_model(self) -> None:
        
        if self._tts is None:
            from TTS.api import TTS
            
            logger.info(f"Loading TTS model: {self.model_name}")
            self._tts = TTS(model_name=self.model_name, progress_bar=False)
            logger.info("TTS model loaded successfully")
    
    def synthesize(
        self,
        text: str,
        output_path: str,
        speed: float = 1.0
    ) -> str:
        
        from utils.exceptions import TTSError
        
        try:
            self._load_model()
            
            logger.info(f"Synthesizing speech: {len(text)} characters")
            
            processed_text = self._preprocess_text(text)
            
            self._tts.tts_to_file(
                text=processed_text,
                file_path=output_path,
                speed=speed
            )
            
            logger.info(f"Speech saved to: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"TTS synthesis failed: {e}")
            raise TTSError(str(e))
    
    def _preprocess_text(self, text: str) -> str:
        
        processed = text.strip()
        
        processed = processed.replace("...", ". ")
        processed = processed.replace("  ", " ")
        
        replacements = {
            "AI": "A.I.",
            "ML": "M.L.",
            "API": "A.P.I.",
            "LLM": "L.L.M."
        }
        
        for abbr, expansion in replacements.items():
            if f" {abbr} " in processed:
                processed = processed.replace(f" {abbr} ", f" {expansion} ")
        
        max_length = 5000
        if len(processed) > max_length:
            sentences = processed.split(". ")
            truncated = []
            current_length = 0
            
            for sentence in sentences:
                if current_length + len(sentence) > max_length:
                    break
                truncated.append(sentence)
                current_length += len(sentence) + 2
            
            processed = ". ".join(truncated)
            if not processed.endswith("."):
                processed += "."
        
        return processed
    
    def list_available_models(self) -> list:
        
        from TTS.api import TTS
        return TTS().list_models()
    
    def unload_model(self) -> None:
        
        if self._tts is not None:
            del self._tts
            self._tts = None
            
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            
            logger.info("TTS model unloaded from memory")

_tts_instance: Optional[TextToSpeech] = None

def get_tts_processor(model_name: Optional[str] = None) -> TextToSpeech:
    
    global _tts_instance
    if _tts_instance is None:
        _tts_instance = TextToSpeech(model_name)
    return _tts_instance

def text_to_speech(
    text: str,
    output_path: str,
    speed: float = 1.0
) -> str:
    
    processor = get_tts_processor()
    return processor.synthesize(text, output_path, speed)
