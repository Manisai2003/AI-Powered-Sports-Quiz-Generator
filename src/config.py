import os
from dotenv import load_dotenv

# Load variables from .env file into the environment
load_dotenv()

# Centralized configuration values used across the app
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    print("[WARNING]: API Key is missing. Check your .env file setup!")
