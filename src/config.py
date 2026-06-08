import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


API_KEY = os.getenv("ANTHROPIC_API_KEY")
BASE_URL = os.getenv("ANTHROPIC_API_URL")
MODEL = os.getenv("ANTHROPIC_MODEL")
WORK_DIR = Path(__file__).resolve().parent.parent
