import os

from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY") or None
AGENT_MODE = os.getenv("AGENT_MODE", "fake")  # "fake" | "gemini"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or None
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
AGENT_TIMEOUT_SECONDS = int(os.getenv("AGENT_TIMEOUT_SECONDS", "20"))
