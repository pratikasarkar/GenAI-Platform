import os
from dotenv import load_dotenv
import anthropic

load_dotenv()

def first_claude_call():
    
    client = anthropic.Anthropic(
        api_key=os.getenv("ANTHROPIC_API_KEY")
    )
    
    response = client.messages.create(
        model="claude-3-5-sonnet-20240620",
        max_tokens=200,
        temperature=0.7,
        system="You are a helpful assistant.",
        messages=[
            {"role": "user", "content": "Hello Claude! What makes you different from other AI assistants?"}
        ]
    )
    
    # Concatenate text from all ContentBlock blocks
    message = "".join(getattr(block, "text", "") for block in response.content)
    
    print("=" * 60)
    print("🎉 Your First Claude API Call!")
    print("=" * 60)
    print(f"\nResponse: {message}")
    print(f"\nMetadata:")
    print(f"  Model: {response.model}")
    print(f"  Usage: {response.usage.input_tokens} tokens")
    print(f"  Completion Tokens: {response.usage.output_tokens} tokens")
    
    cost = (response.usage.input_tokens * 0.003 / 1000) + (response.usage.output_tokens * 0.015 / 1000)
    print(f"  Estimated Cost: ${cost:.6f} USD")
    
    return message

if __name__ == "__main__":
    first_claude_call()