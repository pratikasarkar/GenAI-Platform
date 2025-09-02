"""
Robust LLM Client with Error Handling
Production-ready patterns
"""
import os
import time
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from openai import OpenAI
import logging

load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RobustLLMClient:
    """Production-ready LLM client with error handling"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.max_retries = 3
        self.retry_delay = 1.0
    
    def call_with_retry(
        self,
        messages: list,
        model: str = "gpt-3.5-turbo",
        **kwargs
    ) -> Optional[str]:
        """Make API call with automatic retry on failure"""
        
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Attempt {attempt + 1}/{self.max_retries}")
                
                response = self.client.chat.completions.create(
                    model=model,
                    messages=messages,
                    **kwargs
                )
                
                logger.info(f"Success! Tokens used: {response.usage.total_tokens}")
                return response.choices[0].message.content
                
            except Exception as e:
                logger.error(f"Error on attempt {attempt + 1}: {str(e)}")
                
                # Handle specific errors
                if "rate_limit" in str(e).lower():
                    wait_time = self.retry_delay * (2 ** attempt)  # Exponential backoff
                    logger.info(f"Rate limited. Waiting {wait_time} seconds...")
                    time.sleep(wait_time)
                    
                elif "context_length_exceeded" in str(e).lower():
                    logger.error("Context too long! Truncating...")
                    # Truncate messages and retry
                    messages = self._truncate_messages(messages)
                    
                elif "api_key" in str(e).lower():
                    logger.error("API key issue! Check your .env file")
                    return None
                    
                else:
                    # Generic error - wait and retry
                    if attempt < self.max_retries - 1:
                        time.sleep(self.retry_delay)
        
        logger.error("All retries failed!")
        return None
    
    def _truncate_messages(self, messages: list) -> list:
        """Truncate messages to fit context window"""
        # Keep system message and last few messages
        if len(messages) > 3:
            return [messages[0]] + messages[-2:]  # System + last 2 messages
        return messages
    
    def call_with_fallback(
        self,
        messages: list,
        primary_model: str = "gpt-4",
        fallback_model: str = "gpt-3.5-turbo"
    ) -> Optional[str]:
        """Try expensive model, fall back to cheaper one"""
        
        # Try primary model
        logger.info(f"Trying primary model: {primary_model}")
        response = self.call_with_retry(messages, model=primary_model)
        
        if response:
            return response
        
        # Fall back to cheaper model
        logger.info(f"Falling back to: {fallback_model}")
        return self.call_with_retry(messages, model=fallback_model)

# Example usage
if __name__ == "__main__":
    client = RobustLLMClient()
    
    response = client.call_with_fallback(
        messages=[
            {"role": "user", "content": "What is the meaning of life?"}
        ]
    )
    
    if response:
        print(f"Response: {response}")
    else:
        print("Failed to get response")