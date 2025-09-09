# Create: src/core/prompts/zero_shot.py
"""
Zero-shot prompting techniques
"""
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

class ZeroShotPrompting:
    """Master zero-shot prompting patterns"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def basic_zero_shot(self, task: str, input_text: str):
        """Basic zero-shot with clear instructions"""
        
        prompt = f"""Task: {task}
Input: {input_text}
Output:"""
        
        return self._get_completion(prompt)
    
    def structured_zero_shot(self, input_text: str):
        """Zero-shot with structured instructions"""
        
        prompt = f"""Analyze the following text and provide:
1. Main topic (in 3 words or less)
2. Sentiment (positive/negative/neutral)
3. Key points (maximum 3 bullet points)
4. Suggested action (if any)

Text: {input_text}

Analysis:"""
        
        return self._get_completion(prompt)
    
    def role_based_zero_shot(self, role: str, task: str, input_text: str):
        """Zero-shot with role assignment"""
        
        prompt = f"""As a {role}, {task}

Input: {input_text}

Your {role} response:"""
        
        return self._get_completion(prompt)
    
    def _get_completion(self, prompt: str):
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        return response.choices[0].message.content

# Example usage
zero_shot = ZeroShotPrompting()

# Test different zero-shot approaches
text = "Our Q3 revenue increased by 15% compared to last year, driven mainly by strong performance in the cloud services division."

print("Basic:", zero_shot.basic_zero_shot("Summarize", text))
print()
print("Structured:", zero_shot.structured_zero_shot(text))
print()
print("Role-based:", zero_shot.role_based_zero_shot("Financial Analyst", "analyze this report", text))