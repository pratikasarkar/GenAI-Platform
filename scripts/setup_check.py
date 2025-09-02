"""
setup_check.py
Comprehensive setup verification
"""
import sys
import importlib
from pathlib import Path

def check_python_version():
    """Verify Python version"""
    version = sys.version_info
    print(f"Python Version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major == 3 and version.minor >= 9:
        print("✅ Python version OK")
        return True
    else:
        print("❌ Python 3.9+ required")
        return False

def check_virtual_env():
    """Verify we're in virtual environment"""
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ Virtual environment active")
        return True
    else:
        print("⚠️  Virtual environment not active")
        return False

def check_packages():
    """Check if required packages are installed"""
    packages = {
        'dotenv': 'python-dotenv',
        'pydantic': 'pydantic',
        'fastapi': 'fastapi',
        'pytest': 'pytest',
        'numpy': 'numpy',
        'pandas': 'pandas'
    }
    
    print("\nPackage Status:")
    all_good = True
    
    for import_name, package_name in packages.items():
        try:
            importlib.import_module(import_name)
            print(f"  ✅ {package_name}")
        except ImportError:
            print(f"  ❌ {package_name} not found")
            all_good = False
    
    return all_good

def check_structure():
    """Verify project structure"""
    required_dirs = [
        'src', 'src/core', 'src/api',
        'tests', 'data', 'configs',
        'notebooks', 'scripts', 'docs'
    ]
    
    print("\nProject Structure:")
    all_good = True
    
    for dir_path in required_dirs:
        if Path(dir_path).exists():
            print(f"  ✅ {dir_path}/")
        else:
            print(f"  ❌ {dir_path}/ missing")
            all_good = False
    
    return all_good

def main():
    print("=" * 50)
    print("🔍 GenAI Platform Setup Verification")
    print("=" * 50)
    
    checks = [
        ("Python Version", check_python_version()),
        ("Virtual Environment", check_virtual_env()),
        ("Required Packages", check_packages()),
        ("Project Structure", check_structure())
    ]
    
    print("\n" + "=" * 50)
    print("Summary:")
    print("=" * 50)
    
    all_passed = all(check[1] for check in checks)
    
    if all_passed:
        print("🎉 SUCCESS! Your environment is ready!")
        print("\nNext steps:")
        print("1. Get API keys from OpenAI/Anthropic")
        print("2. Add them to your .env file")
        print("3. Start with Step 2: Your First LLM Call")
    else:
        print("⚠️  Some checks failed. Please fix the issues above.")
        print("\nNeed help? Share the error messages!")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)