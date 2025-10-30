from __future__ import annotations
import os, time, hmac, hashlib, base64
from typing import Tuple

STREAM_SECRET = (os.getenv("STREAM_HMAC_SECRET") or "change-me").encode()
STREAM_BASE_HLS = os.getenv("STREAM_BASE_HLS", "https://media.example.com/hls")
TOKEN_TTL = int(os.getenv("STREAM_TOKEN_TTL", "60"))  # seconds

def _sign(path: str, exp: int) -> str:
    msg = f"{path}{exp}".encode()
    sig = hmac.new(STREAM_SECRET, msg, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(sig).decode().rstrip("=")

def build_signed_hls_url(external_key: str) -> Tuple[str, int]:
    """
    미디어 서버가 /hls/{external_key}/index.m3u8 형태로 서비스한다고 가정.
    """
    path = f"/{external_key}/index.m3u8"
    exp = int(time.time()) + TOKEN_TTL
    sig = _sign(path, exp)
    url = f"{STREAM_BASE_HLS}{path}?exp={exp}&sig={sig}"
    return url, exp
