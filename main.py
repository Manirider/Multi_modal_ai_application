import logging
from typing import Optional, Dict, Any
from pathlib import Path

from config import AppConfig, FeatureFlags, ensure_directories, validate_config

logger = logging.getLogger(__name__)

class MultimodalPipeline:
    
    
    def __init__(self, enable_tts: bool = True):
        
        self.enable_tts = enable_tts and AppConfig.ENABLE_TTS
        ensure_directories()
        
        warnings = validate_config()
        for warning in warnings:
            logger.warning(f"Configuration: {warning}")
    
    def process(
        self,
        text: Optional[str] = None,
        image_path: Optional[str] = None,
        audio_path: Optional[str] = None,
        generate_audio_response: bool = False
    ) -> Dict[str, Any]:
        
        from utils import validate_modality_combination, get_active_modalities
        from utils.exceptions import MultimodalError
        
        result = {
            "response": None,
            "modalities_processed": [],
            "image_analysis": None,
            "audio_transcription": None,
            "audio_response_path": None,
            "metadata": {}
        }
        
        try:
            logger.info("Starting multimodal processing pipeline")
            
            text, image_path, audio_path = validate_modality_combination(
                text, image_path, audio_path
            )
            
            result["modalities_processed"] = get_active_modalities(
                text, image_path, audio_path
            )
            
            logger.info(f"Processing modalities: {result['modalities_processed']}")
            
            image_description = None
            if image_path:
                image_description = self._process_image(image_path)
                result["image_analysis"] = image_description
            
            audio_text = None
            if audio_path:
                audio_text = self._process_audio(audio_path)
                result["audio_transcription"] = audio_text
            
            context = self._fuse_context(
                text=text,
                image_description=image_description,
                audio_text=audio_text,
                image_source=Path(image_path).name if image_path else None,
                audio_source=Path(audio_path).name if audio_path else None
            )
            
            user_query = self._extract_user_query(text, audio_text)
            
            try:
                response = self._generate_response(context, user_query)
                result["response"] = response
            except Exception as llm_error:
                logger.warning(f"LLM call failed, using fallback: {llm_error}")
                fallback_parts = []
                if image_description:
                    fallback_parts.append(f"**Image Analysis**: {image_description}")
                if audio_text:
                    fallback_parts.append(f"**Audio Transcription**: {audio_text}")
                if text:
                    fallback_parts.append(f"**Your Query**: {text}")
                
                if fallback_parts:
                    result["response"] = "⚠️ LLM temporarily unavailable. Here's what I found:\n\n" + "\n\n".join(fallback_parts)
                else:
                    result["response"] = "⚠️ LLM service temporarily unavailable. Please try again in a few seconds."
                result["llm_error"] = str(llm_error)
            
            if generate_audio_response and self.enable_tts and result["response"]:
                audio_output = self._generate_audio_response(result["response"])
                result["audio_response_path"] = audio_output
            
            logger.info("Multimodal processing complete")
            return result
            
        except MultimodalError as e:
            logger.error(f"Pipeline error: {e}")
            result["error"] = e.to_dict()
            return result
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            result["error"] = {"message": str(e), "type": type(e).__name__}
            return result
    
    def _process_image(self, image_path: str) -> str:
        
        from vision import analyze_image
        
        logger.info(f"Processing image: {Path(image_path).name}")
        
        detailed = FeatureFlags.ENABLE_DETAILED_IMAGE_ANALYSIS
        description = analyze_image(image_path, detailed=detailed)
        
        logger.info(f"Image analysis complete: {len(description)} chars")
        return description
    
    def _process_audio(self, audio_path: str) -> str:
        
        from audio import transcribe_audio
        
        logger.info(f"Processing audio: {Path(audio_path).name}")
        
        include_timestamps = FeatureFlags.ENABLE_AUDIO_TIMESTAMPS
        transcription = transcribe_audio(
            audio_path, 
            include_timestamps=include_timestamps
        )
        
        logger.info(f"Transcription complete: {len(transcription)} chars")
        return transcription
    
    def _fuse_context(
        self,
        text: Optional[str],
        image_description: Optional[str],
        audio_text: Optional[str],
        image_source: Optional[str],
        audio_source: Optional[str]
    ) -> str:
        
        from fusion import fuse_context
        
        context = fuse_context(
            text=text,
            image_caption=image_description,
            audio_text=audio_text,
            image_source=image_source,
            audio_source=audio_source
        )
        
        logger.info(f"Context fusion complete: {len(context)} chars")
        return context
    
    def _extract_user_query(
        self, 
        text: Optional[str], 
        audio_text: Optional[str]
    ) -> Optional[str]:
        
        if text and "?" in text:
            return text
        if audio_text and "?" in audio_text:
            return audio_text
        return text or audio_text
    
    def _generate_response(self, context: str, user_query: Optional[str]) -> str:
        
        from llm import build_prompt, generate_response
        
        prompt = build_prompt(context, user_query=user_query)
        response = generate_response(prompt)
        
        logger.info(f"Response generated: {len(response)} chars")
        return response
    
    def _generate_audio_response(self, text: str) -> str:
        
        from audio import text_to_speech
        import uuid
        
        output_path = str(AppConfig.OUTPUT_DIR / f"response_{uuid.uuid4().hex[:8]}.wav")
        audio_path = text_to_speech(text, output_path)
        
        logger.info(f"Audio response generated: {output_path}")
        return audio_path

_pipeline_instance: Optional[MultimodalPipeline] = None

def get_pipeline(enable_tts: bool = True) -> MultimodalPipeline:
    
    global _pipeline_instance
    if _pipeline_instance is None:
        _pipeline_instance = MultimodalPipeline(enable_tts=enable_tts)
    return _pipeline_instance

def run(
    text: Optional[str] = None,
    image_path: Optional[str] = None,
    audio_path: Optional[str] = None,
    generate_audio: bool = False
) -> str:
    
    pipeline = get_pipeline()
    result = pipeline.process(
        text=text,
        image_path=image_path,
        audio_path=audio_path,
        generate_audio_response=generate_audio
    )
    
    if "error" in result:
        error = result["error"]
        raise Exception(error.get("message", "Unknown error"))
    
    return result["response"]

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Multimodal AI Application - Process text, images, and audio"
    )
    parser.add_argument("--text", "-t", type=str, help="Text input")
    parser.add_argument("--image", "-i", type=str, help="Path to image file")
    parser.add_argument("--audio", "-a", type=str, help="Path to audio file")
    parser.add_argument(
        "--speak", "-s", 
        action="store_true", 
        help="Generate audio response"
    )
    
    args = parser.parse_args()
    
    if not any([args.text, args.image, args.audio]):
        parser.error("At least one input (--text, --image, or --audio) is required")
    
    try:
        response = run(
            text=args.text,
            image_path=args.image,
            audio_path=args.audio,
            generate_audio=args.speak
        )
        print("\n" + "="*60)
        print("RESPONSE:")
        print("="*60)
        print(response)
        print("="*60 + "\n")
    except Exception as e:
        print(f"Error: {e}")
        exit(1)
