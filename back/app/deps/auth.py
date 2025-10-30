from __future__ import annotations
import os
from typing import Annotated
import jwt
from jwt import InvalidTokenError, ExpiredSignatureError
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import PoliceStation

security = HTTPBearer(auto_error=True)
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"

class CurrentStation:
    def __init__(self, id: int, code: str, name: str):
        self.id = id
        self.code = code
        self.name = name

def _decode_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")
        return payload
    except ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Access token expired")
    except InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid access token")

def get_current_station(
    creds: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> CurrentStation:
    payload = _decode_access_token(creds.credentials)
    station_id = payload.get("station_id")
    station_code = payload.get("sub")
    station_name = payload.get("station_name")

    if not station_id or not station_code:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Malformed token payload")

    ps = db.get(PoliceStation, station_id)
    if not ps or ps.station_code != station_code:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account not found or mismatched")

    return CurrentStation(id=ps.id, code=ps.station_code, name=ps.station_name)

# WebSocket 등에서 재사용할 수 있도록 export
def decode_access_token_raw(token: str) -> dict:
    return _decode_access_token(token)
