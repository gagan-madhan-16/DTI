import importlib

modules = [
    # Async / Web
    "aiofiles", "anyio", "fastapi", "httpx", "h11", "starlette",
    "uvicorn", "websockets", "click", "typer",

    # Google APIs
    "google.api_core", "googleapiclient", "google.auth",
    "google_auth_httplib2", "google.generativeai",
    "google.ai.generativelanguage", "grpc", "grpc_status",

    # ML / DL
    "transformers", "sentence_transformers", "tokenizers",
    "huggingface_hub", "safetensors", "sklearn",
    "scipy", "numpy", "pandas", "matplotlib", "seaborn", "joblib",

    # Utils
    "contourpy", "cycler", "fonttools", "kiwisolver",
    "markdown_it", "markupsafe", "rich", "orjson",
    "packaging", "regex", "pyparsing", "pygments",
    "threadpoolctl", "typing_extensions", "tzdata",
    "dateutil", "pytz", "six",

    # Image / Audio
    "cv2", "PIL", "pydub", "ffmpy",

    # File / OS
    "fsspec", "filelock",

    # Pydantic
    "pydantic", "pydantic_core", "annotated_types",

    # Networking / Security
    "certifi", "charset_normalizer", "idna", "urllib3", "rsa",
    "proto", "google.protobuf", "pyasn1", "pyasn1_modules",

    # Gradio / UI
    "gradio", "gradio_client", "mdurl", "uritemplate",

    # Misc
    "safehttpx", "shellingham", "exceptiongroup",
]

print("=== Checking modules ===")
failed = []

for module in modules:
    try:
        importlib.import_module(module)
        print(f"[OK] {module}")
    except Exception as e:
        print(f"[FAIL] {module} -> {e}")
        failed.append(module)

print("\n=== Summary ===")
if not failed:
    print("🎉 All modules imported successfully! Your environment is GOOD.")
else:
    print("⚠ Some modules failed to import:")
    for m in failed:
        print("   -", m)
    print("\nFix these before running the project.")
