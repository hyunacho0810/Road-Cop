import redis
from fastapi import HTTPException, status
from datetime import timedelta
import os
from dotenv import load_dotenv

load_dotenv()
REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = os.getenv("REDIS_PORT")
REDIS_DB = os.getenv("REDIS_DB")
TOKEN_BLACKLIST_PREFIX = os.getenv("TOKEN_BLACKLIST_PREFIX")

# Create Redis client
redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB)

def blacklist_token(token: str, expires_in: int = 3600):
    """
    Add a token to the blacklist

    :param token: JWT token to blacklist
    :param expires_in: Expiration time in seconds (default 1 hour)
    """
    try:
        redis_client.setex(f"{TOKEN_BLACKLIST_PREFIX}{token}", expires_in, "blacklisted")
    except Exception as e:
        # Log the error in a production environment
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"success": False, "error": {"message": "Token blacklisting failed"}}
        )

def is_token_blacklisted(token: str) -> bool:
    """
    Check if a token is blacklisted

    :param token: JWT token to check
    :return: True if token is blacklisted, False otherwise
    """
    try:
        return redis_client.exists(f"{TOKEN_BLACKLIST_PREFIX}{token}") == 1
    except Exception as e:
        # Log the error in a production environment
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"success": False, "error": {"message": "Token validation failed"}}
        )