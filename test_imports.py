print("Testing package imports...")

packages_to_test = [
    ("dotenv", "python-dotenv"),
    ("pydantic", "pydantic"),
    ("structlog", "structlog"),
    ("pytest", "pytest"),
    ("fastapi", "fastapi"),
    ("numpy", "numpy"),
    ("pandas", "pandas"),
    ("yaml", "pyyaml"),
    ("omegaconf", "omegaconf")
]

for import_name, package_name in packages_to_test:
    try:
        __import__(import_name)
        print(f"✅ {package_name} imported successfully")
    except ImportError:
        print(f"❌ {package_name} failed to import")

print("\nSetup verification complete!")