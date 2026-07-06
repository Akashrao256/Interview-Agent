"""Application configuration for the interview agent.

This module centralizes environment loading, validation, and runtime paths.
It intentionally contains no interview or model orchestration logic.
"""

from os import getenv
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR: Path = Path(__file__).resolve().parent
OUTPUT_DIR: Path = BASE_DIR / "output"
TRANSCRIPTS_DIR: Path = BASE_DIR / "transcripts"


def _load_required_api_key() -> str:
    """Load and validate the Google API key from environment variables.

    Returns:
        The configured Google API key.

    Raises:
        ValueError: If GOOGLE_API_KEY is not set or is empty.
    """
    api_key = getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY is missing. Add it to your .env file before "
            "running the interview agent."
        )

    return api_key


def _ensure_directories() -> None:
    """Create required runtime directories if they do not already exist."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)


load_dotenv()
_ensure_directories()

GOOGLE_API_KEY: str = _load_required_api_key()
MODEL: str = getenv("MODEL", "gemini-2.5-flash")
