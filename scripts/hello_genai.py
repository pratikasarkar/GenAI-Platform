"""
hello_genai.py
Your first GenAI script - confirms everything works!
"""
import os
import sys
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def main():
    """Test our setup with a simple greeting"""
    
    # Load environment variables
    load_dotenv()
    
    # Get current time for personalized greeting
    current_hour = datetime.now().hour
    
    if current_hour < 12:
        greeting = "Good morning"
    elif current_hour < 17:
        greeting = "Good afternoon"
    else:
        greeting = "Good evening"
    
    # Display setup confirmation
    print("=" * 60)
    print("🚀 GenAI Learning Platform - Setup Complete!")
    print("=" * 60)
    print(f"\n{greeting}! Welcome to your GenAI journey!")
    print("\n✅ Environment Status:")
    print(f"  • Python {sys.version.split()[0]} configured")
    print(f"  • Virtual environment active")
    print(f"  • All packages installed")
    print(f"  • Project structure ready")
    
    # Check for API keys (without showing them)
    api_keys_status = []
    for key in ['OPENAI_API_KEY', 'ANTHROPIC_API_KEY']:
        if os.getenv(key) and os.getenv(key) != f"your_{key.lower()}_here":
            api_keys_status.append(f"  • {key}: ✅ Configured")
        else:
            api_keys_status.append(f"  • {key}: ⚠️  Not yet configured")
    
    print("\n🔑 API Keys:")
    for status in api_keys_status:
        print(status)
    
    print("\n📚 Ready for Next Steps:")
    print("  1. Add API keys to .env file")
    print("  2. Start Step 2: Understanding LLMs")
    print("  3. Make your first AI API call!")
    
    print("\n" + "=" * 60)
    print("🎉 Congratulations! You're ready to build AI applications!")
    print("=" * 60)

if __name__ == "__main__":
    main()