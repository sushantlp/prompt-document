import google.generativeai as genai
import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash')
        
        # Configure generation settings for better output
        self.generation_config = genai.types.GenerationConfig(
            candidate_count=1,
            max_output_tokens=8192,  # Maximum tokens for longer content
            temperature=0.7,
        )
    
    async def generate_content(self, prompt: str) -> Optional[str]:
        """
        Generate content using Gemini AI from a prompt.
        
        Args:
            prompt: The input prompt for content generation
            
        Returns:
            Generated content as string, or None if generation fails
        """
        try:
            logger.info(f"Generating content with Gemini AI for prompt length: {len(prompt)}")
            
            # Generate content with configuration
            response = self.model.generate_content(
                prompt,
                generation_config=self.generation_config
            )
            
            if not response.text:
                logger.error("Gemini AI returned empty response")
                return None
            
            generated_content = response.text.strip()
            logger.info(f"Successfully generated content ({len(generated_content)} characters)")
            
            return generated_content
            
        except Exception as e:
            logger.error(f"Error generating content with Gemini AI: {str(e)}")
            raise Exception(f"Gemini AI generation failed: {str(e)}")
    
    async def generate_content_with_context(self, prompt: str, context: str = None) -> Optional[str]:
        """
        Generate content with additional context.
        
        Args:
            prompt: The main prompt
            context: Additional context to include
            
        Returns:
            Generated content as string
        """
        try:
            full_prompt = prompt
            if context:
                full_prompt = f"Context: {context}\n\nPrompt: {prompt}"
            
            return await self.generate_content(full_prompt)
            
        except Exception as e:
            logger.error(f"Error generating content with context: {str(e)}")
            raise Exception(f"Content generation with context failed: {str(e)}")
    
    def list_available_models(self):
        """
        List all available Gemini models for debugging.
        
        Returns:
            List of available model names
        """
        try:
            models = genai.list_models()
            available_models = []
            for model in models:
                if 'generateContent' in model.supported_generation_methods:
                    available_models.append(model.name)
            return available_models
        except Exception as e:
            logger.error(f"Error listing models: {str(e)}")
            return []