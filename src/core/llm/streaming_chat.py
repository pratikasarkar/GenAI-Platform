"""
Streaming Chat Responses
See responses as they're generated, like ChatGPT
"""
import os
from dotenv import load_dotenv
from openai import OpenAI
import sys

load_dotenv()

class StreamingChatbot:
    """Chatbot with streaming responses"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.conversation = []
    
    def stream_response(self, user_input: str):
        """Stream response token by token"""
        
        # Add user message
        self.conversation.append({"role": "user", "content": user_input})
        
        # Create streaming response
        stream = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=self.conversation,
            temperature=0.7,
            stream=True  # Enable streaming
        )
        
        # Collect full response for history
        full_response = ""
        
        print("\nAssistant: ", end="")
        
        # Process stream
        for chunk in stream:
            if chunk.choices[0].delta.content is not None:
                content = chunk.choices[0].delta.content
                print(content, end="", flush=True)
                full_response += content
        
        print()  # New line after response
        
        # Add to conversation history
        self.conversation.append({"role": "assistant", "content": full_response})
        
        return full_response
    
    def run(self):
        """Run interactive streaming chat"""
        print("=" * 60)
        print("💬 Streaming Chat (watch responses appear in real-time!)")
        print("Type 'quit' to exit")
        print("=" * 60)
        
        while True:
            user_input = input("\nYou: ")
            
            if user_input.lower() == 'quit':
                break
            
            self.stream_response(user_input)

if __name__ == "__main__":
    chatbot = StreamingChatbot()
    chatbot.run()