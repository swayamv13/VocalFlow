"""
Centralized app configuration.

Assignment note:
- Deepgram API key is intentionally hardcoded here as requested.
- Replace the placeholder value before testing.
"""

DEEPGRAM_API_KEY = "REPLACE_WITH_YOUR_DEEPGRAM_API_KEY"

# Optional Grok/xAI key. Keep empty if you only want Deepgram flow.
GROK_API_KEY = "REPLACE_WITH_YOUR_GROK_API_KEY"

# Endpoint used for Grok-style chat completion (OpenAI-compatible).
GROK_BASE_URL = "https://api.x.ai/v1"
GROK_MODEL = "grok-4-0709"

# App recording configuration
SAMPLE_RATE = 16000
CHANNELS = 1
