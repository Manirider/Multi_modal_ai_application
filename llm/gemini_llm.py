import os
import time
import logging
from typing import List, Dict

import google.generativeai as genai
from dotenv import load_dotenv

from utils.exceptions import APIError, ConfigurationError

load_dotenv()
logger = logging.getLogger(__name__)

class GeminiLLM:
    
    
    def __init__(
        self,
        model: str = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
        max_retries: int = 3,
        retry_delay: int = 15
    ):
        self.model_name = model or os.getenv("GEMINI_MODEL", "models/gemini-2.0-flash")
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self._model = None
        
    def _get_model(self):
        
        if self._model is None:
            api_key = os.getenv("GOOGLE_API_KEY")
            if not api_key:
                raise ConfigurationError("GOOGLE_API_KEY", "API key not set")
            
            genai.configure(api_key=api_key)
            self._model = genai.GenerativeModel(self.model_name)
            logger.info(f"Gemini model initialized: {self.model_name}")
        
        return self._model
    
    def generate(self, messages: List[Dict], **kwargs) -> str:
        
        model = self._get_model()
        prompt = self._convert_messages(messages)
        
        last_error = None
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Gemini API attempt {attempt + 1}/{self.max_retries}")
                response = model.generate_content(prompt)
                return response.text
                
            except Exception as e:
                last_error = e
                error_str = str(e).lower()
                
                if "quota" in error_str or "rate" in error_str or "resource_exhausted" in error_str:
                    if attempt < self.max_retries - 1:
                        wait_time = self.retry_delay * (attempt + 1)
                        logger.warning(f"Rate limited. Waiting {wait_time}s before retry...")
                        time.sleep(wait_time)
                        continue
                
                logger.error(f"Gemini API error: {e}")
                raise APIError("Gemini", None, str(e))
        
        logger.error(f"All {self.max_retries} retries failed")
        raise APIError("Gemini", None, f"Rate limit exceeded after {self.max_retries} retries: {last_error}")
    
    def _convert_messages(self, messages: List[Dict]) -> str:
        
        prompt_parts = []
        
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            
            if role == "system":
                prompt_parts.append(f"Instructions: {content}\n\n")
            elif role == "assistant":
                prompt_parts.append(f"Previous response: {content}\n\n")
            else:
                prompt_parts.append(f"{content}\n\n")
        
        return "".join(prompt_parts).strip()

_gemini_llm = None

def get_gemini_llm() -> GeminiLLM:
    
    global _gemini_llm
    if _gemini_llm is None:
        _gemini_llm = GeminiLLM()
    return _gemini_llm
