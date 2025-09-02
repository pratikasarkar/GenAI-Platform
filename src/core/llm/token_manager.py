"""
Token Management and Cost Optimization
"""
import tiktoken
from typing import List, Dict, Tuple
from dataclasses import dataclass

@dataclass
class TokenUsage:
    """Track token usage and costs"""
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    estimated_cost: float
    model: str

class TokenManager:
    """Manage tokens and optimize costs"""
    
    # Pricing per 1K tokens (as of 2024)
    PRICING = {
        "gpt-4": {"input": 0.03, "output": 0.06},
        "gpt-4-turbo": {"input": 0.01, "output": 0.03},
        "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
        "claude-3-opus": {"input": 0.015, "output": 0.075},
        "claude-3-sonnet": {"input": 0.003, "output": 0.015},
        "claude-3-haiku": {"input": 0.00025, "output": 0.00125},
    }
    
    # Max tokens per model
    MAX_TOKENS = {
        "gpt-4": 8192,
        "gpt-4-turbo": 128000,
        "gpt-3.5-turbo": 16385,
        "claude-3": 200000,
    }
    
    def __init__(self):
        self.encoder = tiktoken.encoding_for_model("gpt-4")
        self.total_usage = []
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text"""
        return len(self.encoder.encode(text))
    
    def count_message_tokens(self, messages: List[Dict[str, str]]) -> int:
        """Count tokens in messages (including overhead)"""
        # Each message has overhead tokens
        tokens = 0
        for message in messages:
            tokens += 4  # Message overhead
            tokens += self.count_tokens(message.get("role", ""))
            tokens += self.count_tokens(message.get("content", ""))
        tokens += 2  # Reply overhead
        return tokens
    
    def estimate_cost(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        model: str
    ) -> float:
        """Estimate cost for token usage"""
        if model not in self.PRICING:
            return 0.0
        
        pricing = self.PRICING[model]
        input_cost = (prompt_tokens / 1000) * pricing["input"]
        output_cost = (completion_tokens / 1000) * pricing["output"]
        
        return input_cost + output_cost
    
    def optimize_messages(
        self,
        messages: List[Dict[str, str]],
        max_tokens: int = 4000
    ) -> List[Dict[str, str]]:
        """Optimize messages to fit within token limit"""
        
        current_tokens = self.count_message_tokens(messages)
        
        if current_tokens <= max_tokens:
            return messages
        
        # Strategy 1: Remove middle messages, keep recent context
        optimized = [messages[0]]  # Keep system message
        
        # Add messages from the end until we hit limit
        for message in reversed(messages[1:]):
            test_messages = optimized + [message]
            if self.count_message_tokens(test_messages) <= max_tokens:
                optimized.insert(1, message)
            else:
                break
        
        return optimized
    
    def track_usage(self, usage: TokenUsage):
        """Track token usage for analysis"""
        self.total_usage.append(usage)
    
    def get_usage_report(self) -> Dict:
        """Generate usage report"""
        if not self.total_usage:
            return {"message": "No usage data yet"}
        
        total_cost = sum(u.estimated_cost for u in self.total_usage)
        total_tokens = sum(u.total_tokens for u in self.total_usage)
        
        by_model = {}
        for usage in self.total_usage:
            if usage.model not in by_model:
                by_model[usage.model] = {"cost": 0, "tokens": 0, "calls": 0}
            by_model[usage.model]["cost"] += usage.estimated_cost
            by_model[usage.model]["tokens"] += usage.total_tokens
            by_model[usage.model]["calls"] += 1
        
        return {
            "total_cost": f"${total_cost:.4f}",
            "total_tokens": total_tokens,
            "total_calls": len(self.total_usage),
            "by_model": by_model,
            "average_cost_per_call": f"${total_cost / len(self.total_usage):.4f}"
        }
    
    def suggest_optimization(self, messages: List[Dict], target_response_length: int) -> Dict:
        """Suggest the most cost-effective model"""
        
        prompt_tokens = self.count_message_tokens(messages)
        
        suggestions = []
        
        for model, pricing in self.PRICING.items():
            # Check if prompt fits
            if model in self.MAX_TOKENS and prompt_tokens < self.MAX_TOKENS[model]:
                cost = self.estimate_cost(prompt_tokens, target_response_length, model)
                suggestions.append({
                    "model": model,
                    "estimated_cost": cost,
                    "prompt_tokens": prompt_tokens,
                    "max_tokens": self.MAX_TOKENS.get(model, 0)
                })
        
        # Sort by cost
        suggestions.sort(key=lambda x: x["estimated_cost"])
        
        return {
            "best_value": suggestions[0] if suggestions else None,
            "all_options": suggestions,
            "recommendation": self._get_recommendation(suggestions, target_response_length)
        }
    
    def _get_recommendation(self, suggestions: List[Dict], response_length: int) -> str:
        """Get recommendation based on use case"""
        if not suggestions:
            return "No suitable model found for this prompt length"
        
        if response_length < 100:
            return f"Use {suggestions[0]['model']} for short responses"
        elif response_length < 500:
            return f"Use claude-3-haiku or gpt-3.5-turbo for good balance"
        else:
            return f"Consider gpt-4-turbo for long, complex responses"

# Example usage
if __name__ == "__main__":
    manager = TokenManager()
    
    # Example messages
    messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Explain quantum computing in detail."}
    ]
    
    # Count tokens
    tokens = manager.count_message_tokens(messages)
    print(f"Message tokens: {tokens}")
    
    # Get optimization suggestions
    suggestions = manager.suggest_optimization(messages, target_response_length=500)
    print(f"\nBest model: {suggestions['best_value']}")
    print(f"Recommendation: {suggestions['recommendation']}")