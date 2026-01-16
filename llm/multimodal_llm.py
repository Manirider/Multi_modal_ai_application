import logging
import time
from typing import Optional, Dict, Any, Generator

logger = logging.getLogger(__name__)

class MultimodalLLM:
    
    
    def __init__(
        self,
        model: str = "gpt-4",
        temperature: float = 0.7,
        max_tokens: int = 1024,
        api_key: Optional[str] = None
    ):
        
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client = None
        self._api_key = api_key
    
    def _get_client(self):
        
        if self._client is None:
            from openai import OpenAI
            from config import OPENAI_API_KEY
            
            api_key = self._api_key or OPENAI_API_KEY
            if not api_key:
                from utils.exceptions import ConfigurationError
                raise ConfigurationError(
                    "OPENAI_API_KEY",
                    "API key is required for OpenAI integration"
                )
            
            self._client = OpenAI(api_key=api_key)
            logger.info(f"OpenAI client initialized with model: {self.model}")
        
        return self._client
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_retries: int = 3,
        retry_delay: float = 1.0
    ) -> Dict[str, Any]:
        
        from utils.exceptions import APIError, RateLimitError
        
        client = self._get_client()
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        last_error = None
        
        for attempt in range(max_retries):
            try:
                logger.info(f"LLM request attempt {attempt + 1}/{max_retries}")
                
                response = client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )
                
                result = {
                    "content": response.choices[0].message.content,
                    "model": response.model,
                    "usage": {
                        "prompt_tokens": response.usage.prompt_tokens,
                        "completion_tokens": response.usage.completion_tokens,
                        "total_tokens": response.usage.total_tokens
                    },
                    "finish_reason": response.choices[0].finish_reason
                }
                
                logger.info(
                    f"LLM response generated: {result['usage']['total_tokens']} tokens"
                )
                
                return result
                
            except Exception as e:
                last_error = e
                error_str = str(e).lower()
                
                if "rate limit" in error_str or "429" in error_str:
                    wait_time = retry_delay * (2 ** attempt)
                    logger.warning(f"Rate limit hit, waiting {wait_time}s before retry")
                    time.sleep(wait_time)
                    continue
                
                if "timeout" in error_str or "connection" in error_str:
                    wait_time = retry_delay * (2 ** attempt)
                    logger.warning(f"Connection error, waiting {wait_time}s before retry")
                    time.sleep(wait_time)
                    continue
                
                if "invalid_api_key" in error_str or "authentication" in error_str:
                    raise APIError("OpenAI", 401, str(e))
                
                logger.error(f"LLM error: {e}")
                raise APIError("OpenAI", None, str(e))
        
        if "rate limit" in str(last_error).lower():
            raise RateLimitError("OpenAI")
        raise APIError("OpenAI", None, str(last_error))
    
    def generate_stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None
    ) -> Generator[str, None, None]:
        
        from utils.exceptions import APIError
        
        client = self._get_client()
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                stream=True
            )
            
            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            logger.error(f"LLM streaming error: {e}")
            raise APIError("OpenAI", None, str(e))

_llm_instance: Optional[MultimodalLLM] = None

def get_llm(model: str = "gpt-4") -> MultimodalLLM:
    
    global _llm_instance
    if _llm_instance is None or _llm_instance.model != model:
        _llm_instance = MultimodalLLM(model=model)
    return _llm_instance

def generate_response(prompt: str, system_prompt: Optional[str] = None) -> str:
    
    llm = get_llm()
    result = llm.generate(prompt, system_prompt)
    return result["content"]
