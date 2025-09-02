"""
Your First AI Chatbot
Supports multiple providers and conversation history
"""
import os
from typing import List, Dict, Literal
from dotenv import load_dotenv
from openai import OpenAI
import anthropic

load_dotenv()

class MultiProviderChatbot:
    """Chatbot that can use OpenAI, Anthropic, or Google"""
    
    def __init__(self, provider: str = "openai"):
        self.provider = provider
        self.conversation_history = []
        
        # Initialize the appropriate client
        if provider == "openai":
            self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            self.model = "gpt-3.5-turbo"
        elif provider == "anthropic":
            self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
            self.model = "claude-sonnet-4-20250514"
        
        # System message
        self.system_message = """You are a helpful AI assistant. 
        Be concise but informative in your responses."""
        
        print(f"🤖 Chatbot initialized with {provider} ({self.model})")
    
    def add_message(self, role: str, content: str):
        """Add a message to conversation history"""
        self.conversation_history.append({"role": role, "content": content})
    
    def get_response(self, user_input: str) -> str:
        """Get response from the selected provider"""
        
        # Add user message to history
        self.add_message("user", user_input)
        
        try:
            if self.provider == "openai":
                response = self._get_openai_response()
            elif self.provider == "anthropic":
                response = self._get_anthropic_response()
            
            # Add assistant response to history
            self.add_message("assistant", response)
            
            return response
            
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _get_openai_response(self) -> str:
        """Get response from OpenAI"""
        messages = [{"role": "system", "content": self.system_message}]
        messages.extend(self.conversation_history)
        
        response = self.client.chat.completions.create( # pyright: ignore[reportAttributeAccessIssue]
            model=self.model,
            messages=messages, # type: ignore
            temperature=0.7,
            max_tokens=500
        )
        
        return response.choices[0].message.content # type: ignore
    
    def _get_anthropic_response(self) -> str:
        """Get response from Anthropic"""
        response = self.client.messages.create( # type: ignore
            model=self.model,
            max_tokens=500,
            temperature=0.7,
            system=self.system_message,
            messages=self.conversation_history
        )
        
        return response.content[0].text # type: ignore
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        print("💬 Conversation history cleared")
    
    def run_interactive_chat(self):
        """Run an interactive chat session"""
        print("=" * 60)
        print(f"💬 Interactive Chat with {self.provider}")
        print("Commands: 'quit' to exit, 'clear' to reset, 'switch' to change provider")
        print("=" * 60)
        
        while True:
            # Get user input
            user_input = input("\nYou: ").strip()
            
            # Check for commands
            if user_input.lower() == 'quit':
                print("👋 Goodbye!")
                break
            elif user_input.lower() == 'clear':
                self.clear_history()
                continue
            elif user_input.lower() == 'switch':
                new_provider = input("Enter provider (openai/anthropic): ").strip()
                if new_provider in ["openai", "anthropic"]:
                    # self.__init__(new_provider)  # Old code, replaced below
                    # Recommended: create a new instance to avoid issues with __init__ re-calling
                    self.__class__.__init__(self, new_provider)  # type: ignore  # Explicitly call with correct type
                continue
            
            # Get and display response
            print(f"\n{self.provider.title()}: ", end="")
            response = self.get_response(user_input)
            print(response)

def main():
    """Run the chatbot"""
    print("Choose your AI provider:")
    print("1. OpenAI (GPT-3.5)")
    print("2. Anthropic (Claude)")
    
    choice = input("\nEnter choice (1-2): ").strip()
    
    provider_map = {"1": "openai", "2": "anthropic"}
    provider = provider_map.get(choice, "openai")
    
    # Create and run chatbot
    chatbot = MultiProviderChatbot(provider)
    chatbot.run_interactive_chat()

if __name__ == "__main__":
    main()