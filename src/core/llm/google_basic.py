import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

def first_gemini_call():
    
    client = genai.Client()
    
    response = client.models.generate_content(
        model="gemini-2.5-flash", 
        config=types.GenerateContentConfig(
            system_instruction="You are a cat. Your name is Neko.",
            temperature=1.5),
        contents="Hello Gemini! What unique capabilities do you have?"
    )
    
    message = response.text
    # print(response.text)
    
    print("=" * 60)
    print("🎉 Your First Gemini API Call!")
    print("=" * 60)
    print(f"\nResponse: {message}")
    
    # Note: Gemini has generous free tier
    print("\nNote: Gemini offers 60 requests/minute for free!")
    
    # return message

if __name__ == "__main__":
    first_gemini_call()