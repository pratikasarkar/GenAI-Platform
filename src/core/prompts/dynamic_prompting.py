# Create: src/core/prompts/dynamic_prompting.py
"""
Dynamic prompting that adapts to context and user needs
"""
from typing import Dict, List, Optional, Any
import re
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

class DynamicPromptGenerator:
    """Generate prompts that adapt to context"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.context_history = []
    
    def analyze_user_expertise(self, user_messages: List[str]) -> str:
        """Determine user's expertise level from their messages"""
        
        # Look for indicators of expertise
        beginner_indicators = [
            "what is", "how do i", "beginner", "new to",
            "explain", "simple", "basic", "start"
        ]
        
        expert_indicators = [
            "optimize", "performance", "architecture", "scalability",
            "implementation", "algorithm", "complexity", "distributed"
        ]
        
        beginner_score = sum(
            1 for msg in user_messages 
            for indicator in beginner_indicators 
            if indicator in msg.lower()
        )
        
        expert_score = sum(
            1 for msg in user_messages 
            for indicator in expert_indicators 
            if indicator in msg.lower()
        )
        
        if beginner_score > expert_score:
            return "beginner"
        elif expert_score > beginner_score:
            return "expert"
        else:
            return "intermediate"
    
    def generate_adaptive_prompt(
        self,
        task: str,
        context: Dict[str, Any],
        user_history: Optional[List[str]] = None
    ) -> str:
        """Generate a prompt that adapts to context"""
        
        # Determine user expertise
        expertise = "intermediate"
        if user_history:
            expertise = self.analyze_user_expertise(user_history)
        
        # Adapt language complexity
        complexity_map = {
            "beginner": "Use simple terms and provide analogies. Avoid jargon.",
            "intermediate": "Use technical terms with brief explanations.",
            "expert": "Use technical language freely. Focus on advanced concepts."
        }
        
        # Build dynamic prompt
        prompt_parts = []
        
        # Add expertise-appropriate instruction
        prompt_parts.append(f"[Adjust for {expertise} level user]")
        prompt_parts.append(complexity_map[expertise])
        
        # Add context-specific elements
        if context.get("domain"):
            prompt_parts.append(f"Domain context: {context['domain']}")
        
        if context.get("previous_errors"):
            prompt_parts.append(f"Avoid these previous issues: {context['previous_errors']}")
        
        if context.get("preferences"):
            prompt_parts.append(f"User preferences: {context['preferences']}")
        
        # Add the main task
        prompt_parts.append(f"\nMain task: {task}")
        
        # Add output format based on context
        if context.get("format") == "structured":
            prompt_parts.append("\nProvide response in clear sections with headers.")
        elif context.get("format") == "json":
            prompt_parts.append("\nReturn response as valid JSON.")
        
        return "\n".join(prompt_parts)
    
    def progressive_refinement_prompt(
        self,
        initial_query: str,
        refinements: List[str]
    ) -> str:
        """Build prompts that progressively refine based on feedback"""
        
        prompt = f"Initial request: {initial_query}\n\n"
        
        if refinements:
            prompt += "Based on feedback, please adjust:\n"
            for i, refinement in enumerate(refinements, 1):
                prompt += f"{i}. {refinement}\n"
            
            prompt += "\nProvide an improved response addressing all feedback points."
        
        return prompt
    
    def conditional_prompt_chain(
        self,
        base_task: str,
        conditions: Dict[str, str]
    ) -> str:
        """Create prompts with conditional logic"""
        
        prompt = f"Task: {base_task}\n\n"
        prompt += "Apply the following conditional logic:\n"
        
        for condition, action in conditions.items():
            prompt += f"IF {condition}, THEN {action}\n"
        
        prompt += "\nEvaluate all conditions and provide appropriate response."
        
        return prompt

class PromptOptimizer:
    """Optimize prompts for better performance"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.performance_history = []
    
    def auto_optimize_prompt(
        self,
        initial_prompt: str,
        test_cases: List[Dict[str, str]],
        metric: str = "accuracy"
    ) -> Dict[str, Any]:
        """Automatically optimize a prompt using test cases"""
        
        variations = self._generate_prompt_variations(initial_prompt)
        results = []
        
        for variation in variations:
            score = self._evaluate_prompt(variation, test_cases, metric)
            results.append({
                "prompt": variation,
                "score": score
            })
        
        # Sort by score
        results.sort(key=lambda x: x["score"], reverse=True)
        
        return {
            "best_prompt": results[0]["prompt"],
            "best_score": results[0]["score"],
            "all_results": results,
            "improvement": results[0]["score"] - self._evaluate_prompt(initial_prompt, test_cases, metric)
        }
    
    def _generate_prompt_variations(self, prompt: str) -> List[str]:
        """Generate variations of a prompt"""
        
        variations = [prompt]  # Original
        
        # Add instruction variations
        variations.append(prompt + "\nBe concise and precise.")
        variations.append(prompt + "\nThink step by step before answering.")
        variations.append(f"You are an expert assistant.\n{prompt}")
        
        # Add structure variations
        variations.append(prompt + "\nStructure your response with clear sections.")
        
        # Add emphasis variations
        important_words = re.findall(r'\b[A-Z][A-Z]+\b', prompt)
        if not important_words:
            # Find the main verb/action
            variations.append(prompt.replace("please", "please carefully"))
        
        return variations[:5]  # Limit to 5 variations
    
    def _evaluate_prompt(
        self,
        prompt: str,
        test_cases: List[Dict[str, str]],
        metric: str
    ) -> float:
        """Evaluate a prompt against test cases"""
        
        if metric == "accuracy":
            correct = 0
            for test in test_cases:
                if isinstance(test["input"], dict):
                    input_mapping = {str(k): v for k, v in test["input"].items()}
                else:
                    input_mapping = {"input": test["input"]}
                response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt.format(**input_mapping)}],
                    temperature=0.3
                )
                
                result = response.choices[0].message.content
                if result is not None and test["expected"] in result:
                    correct += 1
            
            return correct / len(test_cases)
        
        return 0.0

# Usage examples
if __name__ == "__main__":
    # Test dynamic prompting
    generator = DynamicPromptGenerator()
    
    # Adaptive prompt based on user expertise
    context = {
        "domain": "machine learning",
        "format": "structured",
        "preferences": "include code examples"
    }
    
    user_history = [
        "What is a neural network?",
        "How do I start with machine learning?"
    ]
    
    adaptive_prompt = generator.generate_adaptive_prompt(
        task="Explain gradient descent",
        context=context,
        user_history=user_history
    )
    
    print("Adaptive Prompt:")
    print(adaptive_prompt)
    print("\n" + "="*60 + "\n")
    
    # Test progressive refinement
    refinements = [
        "Add more mathematical detail",
        "Include a Python example",
        "Explain the intuition better"
    ]
    
    refined_prompt = generator.progressive_refinement_prompt(
        initial_query="Explain backpropagation",
        refinements=refinements
    )
    
    print("Progressive Refinement Prompt:")
    print(refined_prompt)