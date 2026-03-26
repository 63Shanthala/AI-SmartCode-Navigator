# code_summarizer/gemini_config.py

import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv(dotenv_path=".env", override=True)

# Get API key
API_KEY = os.getenv("GEMINI_API_KEY")

# Debug: Print API key status (remove after testing)
print(f"[DEBUG] API Key loaded in gemini_config: {API_KEY[:10] if API_KEY else 'None'}...")

if not API_KEY or API_KEY == "API_Key":  # Check for placeholder
    raise RuntimeError("❌ GEMINI_API_KEY not found or is placeholder. Please add your real API key to .env file")

# Configure genai IMMEDIATELY
genai.configure(api_key=API_KEY)
print("[DEBUG] Gemini configured successfully in gemini_config.py")

def get_model(model_name="models/gemini-2.5-flash"):
    """Returns a configured Gemini model instance."""
    return genai.GenerativeModel(model_name)