import logging
from typing import Optional, Dict, Any, List
from enum import Enum

logger = logging.getLogger(__name__)

class PromptStrategy(Enum):
    
    GENERAL = "general"
    QUESTION_ANSWERING = "question_answering"
    DESCRIPTION = "description"
    ANALYSIS = "analysis"

SYSTEM_PROMPTS = {
    PromptStrategy.GENERAL: "You are a helpful multimodal AI assistant that can understand and synthesize information from text, images, and audio.",

    PromptStrategy.QUESTION_ANSWERING: "You are a precise AI assistant focused on answering questions accurately using all available multimodal context.",

    PromptStrategy.DESCRIPTION: "You are a descriptive AI assistant that provides detailed, vivid descriptions based on multimodal inputs.",

    PromptStrategy.ANALYSIS: "You are an analytical AI assistant that examines multimodal information to provide structured insights and conclusions."
}

class PromptBuilder:
    
    
    def __init__(self):
        
        self.default_strategy = PromptStrategy.GENERAL
    
    def build(
        self,
        context: str,
        strategy: Optional[PromptStrategy] = None,
        user_query: Optional[str] = None,
        additional_instructions: Optional[str] = None
    ) -> Dict[str, Any]:
        
        strategy = strategy or self._detect_strategy(context, user_query)
        system_prompt = SYSTEM_PROMPTS[strategy]
        
        if additional_instructions:
            system_prompt += f"\n\nAdditional Instructions:\n{additional_instructions}"
        
        user_prompt = self._build_user_prompt(context, user_query, strategy)
        
        logger.info(f"Built prompt with strategy: {strategy.value}")
        
        return {
            "system": system_prompt,
            "user": user_prompt,
            "strategy": strategy.value
        }
    
    def _detect_strategy(
        self, 
        context: str, 
        user_query: Optional[str]
    ) -> PromptStrategy:
        
        
        if user_query:
            query_lower = user_query.lower()
            
            question_indicators = ["what", "who", "where", "when", "why", "how", "?"]
            if any(ind in query_lower for ind in question_indicators):
                return PromptStrategy.QUESTION_ANSWERING
            
            analysis_indicators = ["analyze", "examine", "compare", "evaluate", "assess"]
            if any(ind in query_lower for ind in analysis_indicators):
                return PromptStrategy.ANALYSIS
            
            description_indicators = ["describe", "explain", "tell me about", "what is"]
            if any(ind in query_lower for ind in description_indicators):
                return PromptStrategy.DESCRIPTION
        
        return PromptStrategy.GENERAL
    
    def _build_user_prompt(
        self,
        context: str,
        user_query: Optional[str],
        strategy: PromptStrategy
    ) -> str:
        
        
        parts = []
        
        parts.append("# Multimodal Context")
        parts.append("The following information has been extracted from different input sources:\n")
        parts.append(context)
        
        parts.append("\n# Task")
        
        if user_query:
            parts.append(f"User Query: {user_query}\n")
        
        task_instructions = {
            PromptStrategy.GENERAL: 
                "Synthesize all the information above and provide a helpful, coherent response.",
            PromptStrategy.QUESTION_ANSWERING:
                "Answer the user's question by integrating information from all sources above.",
            PromptStrategy.DESCRIPTION:
                "Provide a comprehensive description that integrates all the information above.",
            PromptStrategy.ANALYSIS:
                "Analyze the information above and provide structured insights."
        }
        
        parts.append(task_instructions[strategy])
        
        parts.append("\n# Response Requirements")
        parts.append("- Address ALL provided modalities (text, image, audio) in your response")
        parts.append("- Be specific and reference the actual content provided")
        parts.append("- If sources conflict, acknowledge and reason through the discrepancy")
        parts.append("- Provide a single, coherent answer (not separate responses per modality)")
        
        return "\n".join(parts)
    
    def build_simple(self, context: str) -> str:
        
        prompt_parts = self.build(context)
        return f"{prompt_parts['system']}\n\n{prompt_parts['user']}"

_builder_instance: Optional[PromptBuilder] = None

def get_prompt_builder() -> PromptBuilder:
    
    global _builder_instance
    if _builder_instance is None:
        _builder_instance = PromptBuilder()
    return _builder_instance

def build_prompt(context: str, user_query: Optional[str] = None) -> str:
    
    builder = get_prompt_builder()
    prompt_parts = builder.build(context, user_query=user_query)
    return f"{prompt_parts['system']}\n\n{prompt_parts['user']}"
