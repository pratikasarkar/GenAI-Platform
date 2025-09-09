# Create: src/core/prompts/chain_of_thought.py
"""
Chain of Thought prompting for complex reasoning
"""
from typing import Dict
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

class ChainOfThoughtPrompting:
    """Implement various CoT techniques"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def zero_shot_cot(self, problem: str) -> str:
        """Zero-shot CoT with 'think step by step'"""
        
        prompt = f"""{problem}

Let's think step by step."""
        
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        
        return response.choices[0].message.content or ""
    
    def few_shot_cot(self, problem: str) -> str:
        """Few-shot CoT with reasoning examples"""
        
        prompt = """Problem: If a car travels 60 miles in 1 hour, how far will it travel in 2.5 hours?

Step-by-step solution:
1. Identify what we know: Speed = 60 miles/hour, Time = 2.5 hours
2. Recall the formula: Distance = Speed × Time
3. Calculate: Distance = 60 × 2.5 = 150 miles
Answer: 150 miles

Problem: A store offers a 20% discount on a $80 item. What's the final price?

Step-by-step solution:
1. Original price = $80
2. Discount = 20% of $80 = 0.20 × $80 = $16
3. Final price = Original price - Discount = $80 - $16 = $64
Answer: $64

Problem: """ + problem + """

Step-by-step solution:"""
        
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        
        return response.choices[0].message.content or ""
    
    def self_consistency_cot(self, problem: str, num_samples: int = 3) -> Dict:
        """Generate multiple CoT paths and find consensus"""
        
        prompt = f"""{problem}

Let's solve this step by step. Show all your reasoning."""
        
        solutions = []
        
        for i in range(num_samples):
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7  # Higher temperature for diversity
            )
            solutions.append(response.choices[0].message.content)
        
        # Extract final answers (simplified - you'd want better parsing)
        answers = []
        for solution in solutions:
            # Look for common answer patterns
            lines = solution.split('\n')
            for line in lines:
                if 'answer' in line.lower() or 'therefore' in line.lower():
                    answers.append(line)
        
        return {
            "solutions": solutions,
            "answers_found": answers,
            "num_paths": num_samples
        }
    
    def structured_cot(self, problem: str) -> str:
        """CoT with enforced structure"""
        
        prompt = f"""Solve this problem using the following structure:

PROBLEM: {problem}

SOLUTION:
Step 1 - Understand: [Restate what we're solving]
Step 2 - Identify: [List given information]
Step 3 - Plan: [Describe the approach]
Step 4 - Execute: [Show the calculations/reasoning]
Step 5 - Verify: [Check if the answer makes sense]
Step 6 - Answer: [State the final answer clearly]

Follow this structure exactly:"""
        
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        
        return response.choices[0].message.content or ""

# Test Chain of Thought
cot = ChainOfThoughtPrompting()

problem = "If a bakery sells 120 cookies per day on weekdays and 200 cookies per day on weekends, how many cookies do they sell in a typical week?"

print("Zero-shot CoT:")
print(cot.zero_shot_cot(problem))

print("\nFew-shot CoT:")
print(cot.few_shot_cot(problem))

print("\nSelf Consistency CoT:")
print(cot.self_consistency_cot(problem, num_samples=3))

print("\nStructured CoT:")
print(cot.structured_cot(problem))