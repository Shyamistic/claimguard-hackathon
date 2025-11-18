import google.generativeai as genai
import os
from dotenv import load_dotenv

# --- Configuration ---
load_dotenv()  # Load .env file
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    print("Error: GEMINI_API_KEY not found in .env file.")
    exit()

genai.configure(api_key=GEMINI_API_KEY)

print("--- Finding Models for 'generateContent' ---")

try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"Model found: {m.name}")

except Exception as e:
    print(f"An error occurred: {e}")
    print("\n---")
    print("This usually means your API key is invalid or you haven't enabled:")
    print("1. Billing on your Google Cloud project.")
    print("2. The 'Generative Language API'.")

print("--- Done ---")