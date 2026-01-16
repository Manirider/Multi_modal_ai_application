import logging
from typing import Optional, Dict, Any
from pathlib import Path

from PIL import Image
import torch

logger = logging.getLogger(__name__)

class ImageProcessor:
    
    
    def __init__(self, model_name: str = "Salesforce/blip-image-captioning-large"):
        
        self.model_name = model_name
        self._processor = None
        self._model = None
        self._device = None
    
    @property
    def device(self) -> str:
        
        if self._device is None:
            self._device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info(f"Image processor using device: {self._device}")
        return self._device
    
    def _load_model(self) -> None:
        
        if self._processor is None:
            from transformers import BlipProcessor, BlipForConditionalGeneration
            
            logger.info(f"Loading BLIP model: {self.model_name}")
            
            self._processor = BlipProcessor.from_pretrained(self.model_name)
            self._model = BlipForConditionalGeneration.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
            )
            self._model.to(self.device)
            self._model.eval()
            
            logger.info("BLIP model loaded successfully")
    
    def _load_image(self, image_path: str) -> Image.Image:
        
        image = Image.open(image_path)
        
        if image.mode != "RGB":
            image = image.convert("RGB")
        
        return image
    
    def generate_caption(
        self, 
        image_path: str,
        conditional_text: Optional[str] = None,
        max_length: int = 100,
        num_beams: int = 5
    ) -> str:
        
        from utils.exceptions import ImageProcessingError
        
        try:
            self._load_model()
            image = self._load_image(image_path)
            
            if conditional_text:
                inputs = self._processor(
                    image, 
                    text=conditional_text,
                    return_tensors="pt"
                ).to(self.device)
            else:
                inputs = self._processor(
                    image, 
                    return_tensors="pt"
                ).to(self.device)
            
            if self.device == "cuda":
                inputs = {k: v.half() if v.dtype == torch.float32 else v 
                         for k, v in inputs.items()}
            
            with torch.no_grad():
                output = self._model.generate(
                    **inputs,
                    max_length=max_length,
                    num_beams=num_beams,
                    early_stopping=True
                )
            
            caption = self._processor.decode(output[0], skip_special_tokens=True)
            
            logger.info(f"Generated caption for {Path(image_path).name}: {caption[:50]}...")
            return caption
            
        except Exception as e:
            logger.error(f"Image processing failed: {e}")
            raise ImageProcessingError(str(e), image_path)
    
    def get_detailed_description(self, image_path: str) -> Dict[str, Any]:
        
        from utils.exceptions import ImageProcessingError
        
        try:
            self._load_model()
            image = self._load_image(image_path)
            
            general_caption = self.generate_caption(image_path)
            
            scene_prompts = [
                "this is a photo of",
                "the main subject is",
                "the scene shows"
            ]
            
            descriptions = [general_caption]
            for prompt in scene_prompts:
                try:
                    desc = self.generate_caption(
                        image_path, 
                        conditional_text=prompt,
                        max_length=50,
                        num_beams=3
                    )
                    if desc and desc not in descriptions:
                        descriptions.append(desc)
                except Exception:
                    continue
            
            result = {
                "primary_caption": general_caption,
                "descriptions": descriptions,
                "combined_description": self._combine_descriptions(descriptions)
            }
            
            return result
            
        except ImageProcessingError:
            raise
        except Exception as e:
            logger.error(f"Detailed description failed: {e}")
            raise ImageProcessingError(str(e), image_path)
    
    def _combine_descriptions(self, descriptions: list) -> str:
        
        if len(descriptions) == 1:
            return descriptions[0]
        
        unique_info = []
        seen_phrases = set()
        
        for desc in descriptions:
            desc_lower = desc.lower()
            if desc_lower not in seen_phrases:
                unique_info.append(desc)
                seen_phrases.add(desc_lower)
        
        if len(unique_info) == 1:
            return unique_info[0]
        
        return f"{unique_info[0]}. Additionally: {'; '.join(unique_info[1:])}"
    
    def unload_model(self) -> None:
        
        if self._model is not None:
            del self._model
            del self._processor
            self._model = None
            self._processor = None
            
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            
            logger.info("BLIP model unloaded from memory")

_processor_instance: Optional[ImageProcessor] = None

def get_image_processor() -> ImageProcessor:
    
    global _processor_instance
    if _processor_instance is None:
        _processor_instance = ImageProcessor()
    return _processor_instance

def analyze_image(image_path: str, detailed: bool = False) -> str:
    
    processor = get_image_processor()
    
    if detailed:
        result = processor.get_detailed_description(image_path)
        return result["combined_description"]
    
    return processor.generate_caption(image_path)
