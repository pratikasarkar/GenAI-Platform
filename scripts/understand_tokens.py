# save as: scripts/understand_tokens.py
import tiktoken  # OpenAI's tokenizer

def explore_tokens():
    """Understand how text converts to tokens"""
    
    # Initialize tokenizer for GPT-4
    encoding = tiktoken.encoding_for_model("gpt-4")
    
    # Examples to tokenize
    examples = [
        "Hello",
        "Hello, world!",
        "The quick brown fox jumps over the lazy dog",
        "artificial intelligence",
        "def calculate_sum(a, b):\n    return a + b",
        "🚀🔥💯",  # Emojis
        "你好世界",  # Chinese
    ]
    
    print("=" * 60)
    print("Understanding Tokenization")
    print("=" * 60)
    
    for text in examples:
        tokens = encoding.encode(text)
        token_strings = [encoding.decode([token]) for token in tokens]
        
        print(f"\nText: '{text}'")
        print(f"Token count: {len(tokens)}")
        print(f"Tokens: {token_strings}")
        print(f"Token IDs: {tokens}")
    
    # Cost calculation example
    print("\n" + "=" * 60)
    print("Cost Calculation Example")
    print("=" * 60)
    
    prompt = "I want to learn Generative AI as an end to end framework with all the details like agentic fremaework, RAG, multimodality, multi agentic framework, etc. All the concepts that can be covered in LLM/Computer vision. Consider I am a beginner and you will be the one who will make me understand all the concepts step by step in detail in simple understandable language with a project implementation that will cover all these concepts and that will make me an expert in this topic. You can choose the project of your choice but it should cover all the possible topics that shold be a part of GenAI Engineer. Like zero to hero practically through comprehensive project implementation with details of all the steps/code that you will help in implementing."
    response = """
    I'm excited to help you become proficient in Generative AI! This is an ambitious learning journey, and I want to make sure I tailor the learning path to your needs. Let me clarify a few things first:

    Programming background: Do you have experience with Python and any ML frameworks (PyTorch, TensorFlow), or should we start from Python basics?
    Time commitment: Are you looking for a structured learning plan over several weeks/months, or do you want to dive into an intensive project right away?
    Primary interest: While we'll cover everything, are you more interested in text-based AI (chatbots, document processing), visual AI (image generation, computer vision), or equally interested in both?

    Once I understand your starting point better, I'll dive deep into researching and creating a comprehensive learning path with a full-stack GenAI project that covers:

    LLM fundamentals and fine-tuning
    RAG (Retrieval Augmented Generation) systems
    Multi-agent orchestration
    Computer vision integration
    Multimodal AI systems
    Production deployment considerations
    And all the supporting concepts you'll need

    The project I have in mind would be building an intelligent document processing system that can handle text, images, and multi-agent collaboration - but I can adjust based on your interests!"  # Shortened for example
    """
    prompt_tokens = len(encoding.encode(prompt))
    response_tokens = len(encoding.encode(response))
    
    # GPT-4 pricing (as of 2024)
    input_price = 0.03 / 1000  # $0.03 per 1K tokens
    output_price = 0.06 / 1000  # $0.06 per 1K tokens
    
    cost = (prompt_tokens * input_price) + (response_tokens * output_price)
    
    print(f"Prompt: {prompt_tokens} tokens × ${input_price*1000}/1K = ${prompt_tokens * input_price:.6f}")
    print(f"Response: {response_tokens} tokens × ${output_price*1000}/1K = ${response_tokens * output_price:.6f}")
    print(f"Total cost: ${cost:.6f}")

if __name__ == "__main__":
    # First, install tiktoken
    # pip install tiktoken
    explore_tokens()