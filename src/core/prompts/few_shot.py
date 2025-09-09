# Create: src/core/prompts/few_shot.py
"""
Few-shot learning implementations
"""
from typing import List, Tuple, Dict
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam
import os
from dotenv import load_dotenv

load_dotenv()

class FewShotPrompting:
    """Master few-shot prompting patterns"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
    def _get_completion(self, prompt: str) -> str:
        """Helper to get completion from OpenAI API for a prompt string"""
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant. Follow the pattern shown in the examples."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=500,
            temperature=0.3
        )
        return response.choices[0].message.content or ""
    
    def basic_few_shot(
        self, 
        examples: List[Tuple[str, str]], 
        query: str
        ) -> str:
        """Basic few-shot with input-output examples"""
        
        prompt = ""
        for input_ex, output_ex in examples:
            prompt += f"Input: {input_ex}\nOutput: {output_ex}\n\n"
        
        prompt += f"Input: {query}\nOutput:"
        
        return self._get_completion(prompt)
        
        
    
    def conversational_few_shot(
        self,
        examples: List[Tuple[str, str]],
        query: str
    ) -> str:
        """Few-shot using conversation format"""
        messages: list[ChatCompletionMessageParam] = [
            {"role": "system", "content": "You are a helpful assistant. Follow the pattern shown in the examples."}
        ]
        
        # Add examples as conversation history
        for input_ex, output_ex in examples:
            messages.append({"role": "user", "content": input_ex})
            messages.append({"role": "assistant", "content": output_ex})
        
        # Add actual query
        messages.append({"role": "user", "content": query})
        
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            temperature=0.3
        )
        
        return response.choices[0].message.content or ""
    
    def dynamic_few_shot(
        self,
        task_type: str,
        query: str
    ) -> str:
        """Select examples dynamically based on task type"""
        
        example_bank = {
            "classification": [
                ("The movie was fantastic!", "positive"),
                ("Terrible service, would not recommend.", "negative"),
                ("It was okay, nothing special.", "neutral")
            ],
            "extraction": [
                ("John Smith lives in New York and works at Google.", 
                 "Name: John Smith\nLocation: New York\nCompany: Google"),
                ("Meeting with Sarah Chen from Microsoft tomorrow at 3pm.", 
                 "Name: Sarah Chen\nCompany: Microsoft\nTime: 3pm")
            ],
            "transformation": [
                ("convert this to uppercase: hello", "HELLO"),
                ("convert this to uppercase: world", "WORLD")
            ]
        }
        
        examples = example_bank.get(task_type, [])
        
        if not examples:
            return "Unknown task type"
        
        return self.basic_few_shot(examples, query)

# Test few-shot learning
few_shot = FewShotPrompting()

# Classification example
classification_examples = [
    ("The product exceeded my expectations!", "positive"),
    ("Completely disappointed with the purchase.", "negative"),
    ("It works as described, decent value.", "neutral")
]

result = few_shot.basic_few_shot(
    classification_examples,
    "The customer service was helpful but the product broke after a week."
)
print(f"Basic Few shot classification: {result}")
print()

result = few_shot.conversational_few_shot(
    classification_examples,
    "The customer service was helpful but the product broke after a week."
)
print(f"Conversational few shot classification: {result}")
print()

result = few_shot.dynamic_few_shot(
    "extraction",
    "Alice Johnson from Amazon will visit Seattle next Monday."
)

print(f"Dynamic few shot extraction: {result}")