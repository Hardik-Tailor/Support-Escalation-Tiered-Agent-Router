import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Tier 1: fast + cheap, used inside a plain LangChain chain
TIER1_MODEL = "llama-3.1-8b-instant"

# Tier 2: stronger reasoning + tool use, used inside a LangChain agent
TIER2_MODEL = "openai/gpt-oss-120b"

# If Tier 1's self-reported confidence is below this, escalate to Tier 2
CONFIDENCE_THRESHOLD = 80

LOG_FILE = "logs/resolution_log.csv"
