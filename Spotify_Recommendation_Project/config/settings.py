import os
from dotenv import load_dotenv
from crewai import LLM

load_dotenv()

class Config:
    # API Keys
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    SPOTIFY_CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID')
    SPOTIFY_CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET')

    # Use loopback IP redirect (must match dashboard)
    SPOTIFY_REDIRECT_URI = os.getenv('SPOTIFY_REDIRECT_URI', 'http://127.0.0.1:8888/callback')

    # Scopes for user-based endpoints
    SPOTIFY_SCOPES = "user-read-recently-played user-top-read"

    # Optional fixed market fallback for search when from_token fails
    SPOTIFY_FALLBACK_MARKET = os.getenv('SPOTIFY_FALLBACK_MARKET', 'IN')

    # App settings
    DEFAULT_PLAYLIST_SIZE = 20
    MAX_CANDIDATE_TRACKS = 50
    MIN_MOOD_COMPATIBILITY = 0.3

    @classmethod
    def get_gemini_llm(cls):
        return LLM(
            model='gemini/gemini-2.5-flash',
            api_key=cls.GEMINI_API_KEY,
            temperature=0.3
        )

    @classmethod
    def get_gemini_llm_with_retry(cls):
        return LLM(
            model='gemini/gemini-2.5-flash',
            api_key=cls.GEMINI_API_KEY,
            temperature=0.3,
            request_timeout=30,
            max_retries=3
        )

    @classmethod
    def validate_config(cls):
        required_vars = ['GEMINI_API_KEY', 'SPOTIFY_CLIENT_ID', 'SPOTIFY_CLIENT_SECRET']
        missing_vars = [v for v in required_vars if not getattr(cls, v)]
        if missing_vars:
            raise ValueError(f"Missing environment variables: {', '.join(missing_vars)}")
        return True
