"""
Bring Your Own Key (BYOK) Management Module for Tattvya AI.

Enables users to supply their personal Gemini API keys (Free tier, Pay-as-you-go, or Enterprise),
validates connectivity, handles 429 quota backoff, and persists session preferences.
"""

import os
import re
from pathlib import Path
from typing import Tuple, List, Optional
import google.generativeai as genai


DEFAULT_MODELS = [
    "models/gemini-1.5-pro-latest",
    "models/gemini-1.5-pro",
    "models/gemini-1.5-flash",
    "models/gemini-2.0-flash-exp",
    "models/gemini-1.0-pro"
]


def mask_key(api_key: Optional[str]) -> str:
    """Masks an API key showing only prefix and suffix (e.g. AIzaSy...9aop4)."""
    if not api_key:
        return "Not Configured"
    clean = api_key.strip()
    if len(clean) <= 10:
        return "******"
    return f"{clean[:8]}...{clean[-5:]}"


def validate_gemini_key(api_key: str) -> Tuple[bool, str, List[str]]:
    """
    Validates a Gemini API key by making a lightweight metadata call.
    Returns: (is_valid, message, list_of_supported_models)
    """
    clean_key = (api_key or "").strip()
    if not clean_key:
        return False, "API key is empty.", []

    if not clean_key.startswith("AIzaSy") and len(clean_key) < 20:
        return False, "Invalid key format (Google Gemini keys typically start with 'AIzaSy').", []

    try:
        genai.configure(api_key=clean_key)
        # Query models to verify key permissions and active account
        models = []
        try:
            for m in genai.list_models():
                if "generateContent" in m.supported_generation_methods:
                    models.append(m.name)
        except Exception as list_err:
            # If list_models fails or is restricted, do a minimal 1-token generation test
            test_model = genai.GenerativeModel("models/gemini-1.5-flash")
            resp = test_model.generate_content("ping", generation_config={"max_output_tokens": 2})
            if resp and resp.text:
                return True, "Key verified successfully via direct probe.", DEFAULT_MODELS
            raise list_err

        if models:
            return True, f"Key verified! {len(models)} models available.", models
        return True, "Key validated with standard model tier.", DEFAULT_MODELS

    except Exception as e:
        err_msg = str(e)
        if "API_KEY_INVALID" in err_msg or "API key not valid" in err_msg or "400" in err_msg:
            return False, "Invalid API Key: The key was rejected by Google Gemini.", []
        if "RESOURCE_EXHAUSTED" in err_msg or "429" in err_msg:
            return True, "Key valid but currently rate-limited (Quota 429). Will use backoff.", DEFAULT_MODELS
        return False, f"Validation failed: {err_msg[:120]}", []


def save_key_to_env(api_key: str, env_file_path: Optional[Path] = None) -> bool:
    """Persists user API key into local .env file safely."""
    if not api_key:
        return False

    clean_key = api_key.strip()
    target_path = env_file_path or (Path(__file__).resolve().parents[1] / ".env")

    try:
        content = ""
        if target_path.exists():
            content = target_path.read_text(encoding="utf-8")

        # Replace existing GEMINI_API_KEY lines or append
        if re.search(r"^GEMINI_API_KEY=.*$", content, flags=re.MULTILINE):
            new_content = re.sub(r"^GEMINI_API_KEY=.*$", f"GEMINI_API_KEY={clean_key}", content, flags=re.MULTILINE)
        else:
            new_content = content.strip() + f"\nGEMINI_API_KEY={clean_key}\n"

        target_path.write_text(new_content.strip() + "\n", encoding="utf-8")
        os.environ["GEMINI_API_KEY"] = clean_key
        return True
    except Exception:
        return False


def get_active_byok(session_key: Optional[str] = None) -> Tuple[Optional[str], str]:
    """
    Resolves the active BYOK API key according to resolution priority:
    1. Explicit session key provided by user in UI/request
    2. Environment variable GEMINI_API_KEY
    Returns: (resolved_key, source_description)
    """
    if session_key and session_key.strip():
        return session_key.strip(), "User Session (BYOK)"

    env_key = os.getenv("GEMINI_API_KEY")
    if env_key and env_key.strip():
        return env_key.strip(), "Environment (.env)"

    return None, "Offline / No Key (Deterministic Fallbacks)"
