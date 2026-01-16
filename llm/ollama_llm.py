import os
import logging
import requests
from typing import List, Dict

from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class OllamaLLM:
    
    def __init__(
        self,
        model: str = None,
        base_url: str = None,
        temperature: float = 0.7
    ):
        self.model_name = model or os.getenv("OLLAMA_MODEL", "phi3")
        self.base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.temperature = temperature
        
    def generate(self, messages: List[Dict], **kwargs) -> str:
        prompt = self._convert_messages(messages)
        
        try:
            logger.info(f"Ollama API call with model: {self.model_name}")
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model_name,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": self.temperature
                    }
                },
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "")
            else:
                logger.error(f"Ollama error: {response.status_code} - {response.text}")
                raise Exception(f"Ollama error: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            logger.error("Cannot connect to Ollama. Make sure Ollama is running.")
            raise Exception("Ollama not running. Start it with: ollama serve")
        except Exception as e:
            logger.error(f"Ollama error: {e}")
            raise
    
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

_ollama_llm = None

def get_ollama_llm() -> OllamaLLM:
    global _ollama_llm
    if _ollama_llm is None:
        _ollama_llm = OllamaLLM()
    return _ollama_llm
