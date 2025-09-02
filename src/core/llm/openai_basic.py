import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def first_openai_call():
    
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        organization=os.getenv("OPENAI_ORG_ID", None)  # Optional: Use org ID if set
        )
    
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Hello, this is my first API call. Can you explain what just happened?"}
        ],
        temperature=0.7,
        max_tokens=200
    )
    
    message = response.choices[0].message.content
    
    print("=" * 60)
    print("🎉 Your First OpenAI API Call!")
    print("=" * 60)
    print(f"\nResponse: {message}")
    print("\nMetadata:")
    print(f"    Model: {response.model}")
    if response.usage is not None:
        print(f"    Usage: {response.usage.total_tokens} tokens")
        print(f"    Prompt Tokens: {response.usage.prompt_tokens} tokens")
        print(f"    Completion Tokens: {response.usage.completion_tokens} tokens")
        cost = (response.usage.prompt_tokens * 0.0005 / 1000) + (response.usage.completion_tokens * 0.0015 / 1000)
        print(f"    Estimated Cost: ${cost:.6f} USD")
    else:
        print("    Usage information is not available.")
    
    return message

if __name__ == "__main__":
    first_openai_call()