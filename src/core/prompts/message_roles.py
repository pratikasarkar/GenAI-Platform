# Create: src/core/prompts/message_roles.py
"""
Understanding and using message roles effectively
"""
from openai import OpenAI
import os
from dotenv import load_dotenv
from typing import List, Dict

load_dotenv()

class MessageRoleExplorer:
    """Explore how different message roles affect AI behavior"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def test_system_message_impact(self):
        """See how system messages shape responses"""
        
        user_query = "Tell me about Python"
        
        system_messages = {
            "Expert": "You are a senior Python developer with 15 years of experience. Be technical and detailed.",
            "Beginner Teacher": "You are a patient teacher explaining to someone who has never programmed before. Use simple analogies.",
            "Pirate": "You are a pirate. Speak like a pirate while remaining helpful and accurate.",
            "Critic": "You are a critical code reviewer. Focus on potential issues and best practices.",
            "5-year-old": "Explain everything as if talking to a 5-year-old child. Use very simple words."
        }
        
        print("=" * 60)
        print("System Message Impact Test")
        print("=" * 60)
        print(f"User Query: '{user_query}'")
        print("-" * 60)
        
        for persona, system_msg in system_messages.items():
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_msg},
                    {"role": "user", "content": user_query}
                ],
                max_tokens=100,
                temperature=0.7
            )
            
            print(f"\n🎭 {persona}:")
            print(f"System: {system_msg[:50]}...")
            print(f"Response: {response.choices[0].message.content}")
            print("-" * 40)
    
    def test_conversation_context(self):
        """Show how conversation history affects responses"""
        
        conversations = [
            # Conversation 1: Without context
            {
                "name": "No Context",
                "messages": [
                    {"role": "user", "content": "What's the capital?"}
                ]
            },
            # Conversation 2: With context
            {
                "name": "With Context",
                "messages": [
                    {"role": "user", "content": "I'm planning a trip to France."},
                    {"role": "assistant", "content": "France is a beautiful country! Are you visiting Paris or other regions?"},
                    {"role": "user", "content": "What's the capital?"}
                ]
            }
        ]
        
        print("\n" + "=" * 60)
        print("Context Impact Test")
        print("=" * 60)
        
        for conv in conversations:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=conv["messages"],
                max_tokens=50
            )
            
            print(f"\n{conv['name']}:")
            print(f"Messages: {len(conv['messages'])}")
            print(f"Response: {response.choices[0].message.content}")

if __name__ == "__main__":
    explorer = MessageRoleExplorer()
    explorer.test_system_message_impact()
    explorer.test_conversation_context()