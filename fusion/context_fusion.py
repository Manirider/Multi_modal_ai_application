import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)

class Modality(Enum):
    
    TEXT = "text"
    IMAGE = "image"
    AUDIO = "audio"

@dataclass
class ModalityInput:
    
    modality: Modality
    content: str
    source: Optional[str] = None
    confidence: Optional[float] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class FusedContext:
    
    inputs: List[ModalityInput] = field(default_factory=list)
    
    @property
    def active_modalities(self) -> List[Modality]:
        
        return [inp.modality for inp in self.inputs]
    
    @property
    def modality_count(self) -> int:
        
        return len(self.inputs)
    
    def get_by_modality(self, modality: Modality) -> Optional[ModalityInput]:
        
        for inp in self.inputs:
            if inp.modality == modality:
                return inp
        return None
    
    def has_modality(self, modality: Modality) -> bool:
        
        return modality in self.active_modalities
    
    def to_structured_text(self) -> str:
        
        sections = []
        
        modality_labels = {
            Modality.TEXT: "USER TEXT INPUT",
            Modality.IMAGE: "IMAGE ANALYSIS",
            Modality.AUDIO: "AUDIO TRANSCRIPTION"
        }
        
        modality_order = [Modality.TEXT, Modality.IMAGE, Modality.AUDIO]
        
        for modality in modality_order:
            inp = self.get_by_modality(modality)
            if inp:
                label = modality_labels[modality]
                section = f"[{label}]\n{inp.content}"
                
                if inp.source:
                    section += f"\n(Source: {inp.source})"
                
                sections.append(section)
        
        return "\n\n".join(sections)
    
    def to_dict(self) -> Dict[str, Any]:
        
        return {
            "modality_count": self.modality_count,
            "active_modalities": [m.value for m in self.active_modalities],
            "inputs": [
                {
                    "modality": inp.modality.value,
                    "content": inp.content,
                    "source": inp.source,
                    "confidence": inp.confidence,
                    "metadata": inp.metadata
                }
                for inp in self.inputs
            ]
        }

class ContextFusion:
    
    
    def __init__(self, max_context_length: int = 4000):
        
        self.max_context_length = max_context_length
    
    def fuse(
        self,
        text: Optional[str] = None,
        image_description: Optional[str] = None,
        audio_transcription: Optional[str] = None,
        image_source: Optional[str] = None,
        audio_source: Optional[str] = None
    ) -> FusedContext:
        
        from utils.exceptions import FusionError
        
        context = FusedContext()
        
        try:
            if text and text.strip():
                context.inputs.append(ModalityInput(
                    modality=Modality.TEXT,
                    content=self._preprocess_text(text),
                    source="user_input"
                ))
            
            if image_description and image_description.strip():
                context.inputs.append(ModalityInput(
                    modality=Modality.IMAGE,
                    content=self._preprocess_text(image_description),
                    source=image_source
                ))
            
            if audio_transcription and audio_transcription.strip():
                context.inputs.append(ModalityInput(
                    modality=Modality.AUDIO,
                    content=self._preprocess_text(audio_transcription),
                    source=audio_source
                ))
            
            if context.modality_count == 0:
                raise FusionError("No valid inputs provided for fusion")
            
            self._apply_length_constraints(context)
            
            logger.info(
                f"Context fusion complete: {context.modality_count} modalities "
                f"({', '.join(m.value for m in context.active_modalities)})"
            )
            
            return context
            
        except FusionError:
            raise
        except Exception as e:
            logger.error(f"Context fusion failed: {e}")
            raise FusionError(str(e))
    
    def _preprocess_text(self, text: str) -> str:
        
        text = text.strip()
        
        while "  " in text:
            text = text.replace("  ", " ")
        
        text = text.replace("\t", " ")
        
        lines = text.split("\n")
        lines = [line.strip() for line in lines if line.strip()]
        text = "\n".join(lines)
        
        return text
    
    def _apply_length_constraints(self, context: FusedContext) -> None:
        
        total_length = sum(len(inp.content) for inp in context.inputs)
        
        if total_length <= self.max_context_length:
            return
        
        per_modality_limit = self.max_context_length // context.modality_count
        
        for inp in context.inputs:
            if len(inp.content) > per_modality_limit:
                inp.content = self._truncate_intelligently(
                    inp.content, 
                    per_modality_limit
                )
                inp.metadata["truncated"] = True
    
    def _truncate_intelligently(self, text: str, max_length: int) -> str:
        
        if len(text) <= max_length:
            return text
        
        truncated = text[:max_length]
        
        last_period = truncated.rfind(".")
        last_question = truncated.rfind("?")
        last_exclaim = truncated.rfind("!")
        
        last_sentence_end = max(last_period, last_question, last_exclaim)
        
        if last_sentence_end > max_length * 0.5:
            return truncated[:last_sentence_end + 1]
        
        last_space = truncated.rfind(" ")
        if last_space > max_length * 0.8:
            return truncated[:last_space] + "..."
        
        return truncated + "..."

_fusion_instance: Optional[ContextFusion] = None

def get_fusion_engine(max_context_length: int = 4000) -> ContextFusion:
    
    global _fusion_instance
    if _fusion_instance is None:
        _fusion_instance = ContextFusion(max_context_length)
    return _fusion_instance

def fuse_context(
    text: Optional[str] = None,
    image_caption: Optional[str] = None,
    audio_text: Optional[str] = None,
    image_source: Optional[str] = None,
    audio_source: Optional[str] = None
) -> str:
    
    engine = get_fusion_engine()
    fused = engine.fuse(
        text=text,
        image_description=image_caption,
        audio_transcription=audio_text,
        image_source=image_source,
        audio_source=audio_source
    )
    return fused.to_structured_text()
