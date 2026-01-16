

import os
import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path


pytest_plugins = ('pytest_asyncio',)


class TestValidators:
    """Tests for input validation."""
    
    def test_validate_text_valid(self):
        from utils.validators import validate_text
        result = validate_text("Hello world")
        assert result == "Hello world"
    
    def test_validate_text_strips_whitespace(self):
        from utils.validators import validate_text
        result = validate_text("  Hello world  ")
        assert result == "Hello world"
    
    def test_validate_text_none_not_required(self):
        from utils.validators import validate_text
        result = validate_text(None, required=False)
        assert result is None
    
    def test_validate_text_none_required_raises(self):
        from utils.validators import validate_text
        from utils.exceptions import ValidationError
        with pytest.raises(ValidationError):
            validate_text(None, required=True)
    
    def test_validate_text_too_long_raises(self):
        from utils.validators import validate_text
        from utils.exceptions import ValidationError
        long_text = "a" * 11000
        with pytest.raises(ValidationError):
            validate_text(long_text)


class TestFileHandler:
    
    def test_get_file_extension(self):
        from utils.file_handler import get_file_extension
        assert get_file_extension("test.jpg") == ".jpg"
        assert get_file_extension("test.PNG") == ".png"
    
    def test_get_mime_type(self):
        from utils.file_handler import get_mime_type
        assert get_mime_type("test.jpg") == "image/jpeg"
        assert get_mime_type("test.wav") == "audio/wav"
        assert get_mime_type("test.unknown") == "application/octet-stream"


class TestExceptions:
    
    def test_validation_error(self):
        from utils.exceptions import ValidationError, ErrorCode
        error = ValidationError("Test error")
        assert error.error_code == ErrorCode.INVALID_INPUT
        
        error_dict = error.to_dict()
        assert error_dict["error"] is True
        assert "E001" in error_dict["code"]
    
    def test_unsupported_format_error(self):
        from utils.exceptions import UnsupportedFormatError
        error = UnsupportedFormatError("image", [".jpg", ".png"])
        assert "Unsupported image format" in str(error)
        
        error_dict = error.to_dict()
        assert [".jpg", ".png"] == error_dict["details"]["supported_formats"]


class TestContextFusion:
    
    def test_fuse_text_only(self):
        from fusion.context_fusion import fuse_context
        result = fuse_context(text="Hello world")
        assert "USER TEXT INPUT" in result
        assert "Hello world" in result
    
    def test_fuse_multiple_modalities(self):
        from fusion.context_fusion import fuse_context
        result = fuse_context(
            text="Question here",
            image_caption="A beautiful sunset",
            audio_text="Spoken words"
        )
        assert "USER TEXT INPUT" in result
        assert "IMAGE ANALYSIS" in result
        assert "AUDIO TRANSCRIPTION" in result
    
    def test_fuse_empty_raises(self):
        from fusion.context_fusion import ContextFusion
        from utils.exceptions import FusionError
        fusion = ContextFusion()
        with pytest.raises(FusionError):
            fusion.fuse()


class TestPromptBuilder:
    
    def test_build_prompt_basic(self):
        from llm.prompt_builder import build_prompt
        result = build_prompt("Test context")
        assert "Test context" in result
        assert "multimodal" in result.lower()
    
    def test_detect_question_strategy(self):
        from llm.prompt_builder import PromptBuilder, PromptStrategy
        builder = PromptBuilder()
        strategy = builder._detect_strategy("context", "What is this?")
        assert strategy == PromptStrategy.QUESTION_ANSWERING
    
    def test_detect_analysis_strategy(self):
        from llm.prompt_builder import PromptBuilder, PromptStrategy
        builder = PromptBuilder()
        strategy = builder._detect_strategy("context", "Analyze this data")
        assert strategy == PromptStrategy.ANALYSIS


class TestFusedContext:
    
    def test_fused_context_properties(self):
        from fusion.context_fusion import FusedContext, ModalityInput, Modality
        
        context = FusedContext()
        context.inputs.append(ModalityInput(
            modality=Modality.TEXT,
            content="Test"
        ))
        context.inputs.append(ModalityInput(
            modality=Modality.IMAGE,
            content="Image desc"
        ))
        
        assert context.modality_count == 2
        assert Modality.TEXT in context.active_modalities
        assert context.has_modality(Modality.TEXT)
        assert not context.has_modality(Modality.AUDIO)
    
    def test_fused_context_to_dict(self):
        from fusion.context_fusion import FusedContext, ModalityInput, Modality
        
        context = FusedContext()
        context.inputs.append(ModalityInput(
            modality=Modality.TEXT,
            content="Test"
        ))
        
        result = context.to_dict()
        assert result["modality_count"] == 1
        assert "text" in result["active_modalities"]


class TestConfig:
    
    def test_model_config_defaults(self):
        from config import ModelConfig
        assert ModelConfig.LLM_MODEL == "gpt-4"
        assert ModelConfig.WHISPER_MODEL in ["tiny", "base", "small", "medium", "large"]
    
    def test_app_config_defaults(self):
        from config import AppConfig
        assert AppConfig.PORT == 8000
        assert AppConfig.MAX_IMAGE_SIZE_MB > 0


class TestAPIModels:
    
    def test_process_response_valid(self):
        from api.models import ProcessResponse
        response = ProcessResponse(
            success=True,
            response="Test response",
            modalities_processed=["text", "image"]
        )
        assert response.success is True
        assert len(response.modalities_processed) == 2
    
    def test_error_response(self):
        from api.models import ErrorResponse
        response = ErrorResponse(
            code="E001",
            message="Test error"
        )
        assert response.error is True
        assert response.code == "E001"


@pytest.mark.asyncio
class TestAPIEndpoints:
    
    async def test_health_endpoint(self):
        from httpx import AsyncClient
        from app import app
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/health")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
    
    async def test_root_endpoint(self):
        from httpx import AsyncClient
        from app import app
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/")
            assert response.status_code == 200
            data = response.json()
            assert "Multimodal AI Application" in data["name"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
