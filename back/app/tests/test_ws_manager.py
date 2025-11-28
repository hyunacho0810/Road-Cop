# app/tests/test_ws_manager.py

import pytest
from unittest.mock import AsyncMock, patch

from app.utils.ws_manager import ws_manager


# anyio가 asyncio만 쓰도록 백엔드 강제
@pytest.fixture(scope="module")
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_broadcast_json():
    fake_sio = AsyncMock()

    # app.utils.ws_manager 모듈 안의 sio 를 mock
    with patch("app.utils.ws_manager.sio", fake_sio):
        message = {"hello": "world"}

        await ws_manager.broadcast_json(1, message)

        fake_sio.emit.assert_awaited_once_with(
            "message",
            message,
            room="station_1",
        )


@pytest.mark.anyio
async def test_broadcast_event():
    fake_sio = AsyncMock()

    with patch("app.utils.ws_manager.sio", fake_sio):
        payload = {"count": 123}

        await ws_manager.broadcast_event(2, payload)

        fake_sio.emit.assert_awaited_once_with(
            "update",
            {"type": "update", "payload": payload},
            room="station_2",
        )
