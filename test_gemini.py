# File: test_gemini.py
import google.generativeai as genai
from dotenv import load_dotenv
import os
import time

print("Loading .env file...")
load_dotenv()

api_key = os.getenv("api_key")
if not api_key:
    print("--- ERROR: 'api_key' not found in .env file. ---")
    exit()

print("API key found. Configuring model...")
genai.configure(api_key=api_key)

try:
    model = genai.GenerativeModel('gemini-2.0-flash') # Or 'gemini-pro'

    print("\n--- Test: Generating content... ---")
    start_time = time.time()

    response = model.generate_content("What is the capital of France?")

    end_time = time.time()
    print(f"--- Success! Response received in {end_time - start_time:.2f} seconds. ---")
    print("Response:", response.text)

except Exception as e:
    print("\n!!!!!!!!!!!!!!!!! API CALL FAILED !!!!!!!!!!!!!!!!!!")
    print(f"Error: {e}")
    print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
    print("\nThis almost always means:")
    print("1. Your API key is wrong or has been revoked.")
    print("2. You have not enabled BILLING on your Google Cloud project.")
    print("3. You have not 'Enabled' the Generative AI API in your project.")