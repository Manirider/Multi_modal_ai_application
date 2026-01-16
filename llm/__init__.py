"""
LLM Package Initialization

Supports Google Gemini, OpenAI, and Ollama (local, free, unlimited) backends.
"""

import os
from dotenv import load_dotenv

load_dotenv()

from llm.prompt_builder import (
    PromptBuilder,
    PromptStrategy,
    get_prompt_builder,
    build_prompt
)

# Determine which LLM to use based on LLM_PROVIDER env var
# Options: "ollama" (free, local), "gemini", "openai"
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower()

if LLM_PROVIDER == "openai" and os.getenv("OPENAI_API_KEY"):
    from llm.multimodal_llm import (
        MultimodalLLM,
        get_llm,
        generate_response
    )
elif LLM_PROVIDER == "gemini" and os.getenv("GOOGLE_API_KEY"):
    from llm.gemini_llm import GeminiLLM, get_gemini_llm
    
    def get_llm():
        return get_gemini_llm()
    
    def generate_response(prompt: str) -> str:
        """Generate a response using Gemini LLM."""
        llm = get_gemini_llm()
        messages = [{"role": "user", "content": prompt}]
        return llm.generate(messages)
    
    MultimodalLLM = GeminiLLM
else:
    # Default to Ollama (free, unlimited, runs locally)
    from llm.ollama_llm import OllamaLLM, get_ollama_llm
    
    def get_llm():
        return get_ollama_llm()
    
    def generate_response(prompt: str) -> str:
        """Generate a response using Ollama (local, free, unlimited)."""
        llm = get_ollama_llm()
        messages = [{"role": "user", "content": prompt}]
        return llm.generate(messages)
    
    MultimodalLLM = OllamaLLM

__all__ = [
    "PromptBuilder",
    "PromptStrategy",
    "get_prompt_builder",
    "build_prompt",
    "MultimodalLLM",
    "get_llm",
    "generate_response"
]


