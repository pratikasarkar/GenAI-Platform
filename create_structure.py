# Save this as create_structure.py and run it
import os

folders = [
    "src/core/llm",
    "src/core/rag", 
    "src/core/agents",
    "src/api",
    "src/utils",
    "tests",
    "data/raw",
    "data/processed",
    "data/embeddings",
    "configs",
    "notebooks",
    "scripts",
    "docs",
    ".vscode"
]

for folder in folders:
    os.makedirs(folder, exist_ok=True)
    # Create __init__.py in Python packages
    if "src" in folder or "tests" in folder:
        init_file = os.path.join(folder, "__init__.py")
        open(init_file, 'a').close()

print("✅ Project structure created successfully!")