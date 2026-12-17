"""Persistent-connection Edge TTS client.

The stock edge-tts flow opens a fresh websocket per synthesis. Measured
cost of that handshake is ~0.9s warm (~2.3s cold) before the first audio
byte — and because a voice reply is synthesised sentence-by-sentence, the
first segment carries this fixed cost directly into perceived reply
latency.

The service protocol supports sequential synthesis rounds on one
connection (edge-tts itself issues multiple SSML requests per websocket
for long texts). This module keeps a single long-lived connection on a
dedicated event-loop thread and serialises synthesis rounds over it:
after the one-time handshake each round costs only the SSML roundtrip
plus generation (~200-500ms typically).

Reliability contract: any failure raises — callers fall back to the
stock per-connection client, so this is purely a latency optimisation,
never a single point of failure.
"""

from __future__ import annotations

import asyncio
import ssl
import threading
import time
from xml.sax.saxutils import escape

import certifi

try:  # pragma: no cover - import shape depends on edge-tts version
    import aiohttp
    from edge_tts.communicate import (
        connect_id,
        date_to_string,
        get_headers_and_data,
        mkssml,
        remove_incompatible_characters,
        ssml_headers_plus_data,
    )
    from edge_tts.constants import SEC_MS_GEC_VERSION, WSS_HEADERS, WSS_URL
    from edge_tts.data_classes import TTSConfig
    from edge_tts.drm import DRM

    _AVAILABLE = True
    _SSL_CTX = ssl.create_default_context(cafile=certifi.where())
except Exception:  # pragma: no cover
    _AVAILABLE = False


class PersistentTTSError(Exception):
    pass


class _Manager:
    """Owns the event loop thread and the single websocket connection."""

    def __init__(self) -> None:
        self.loop: asyncio.AbstractEventLoop | None = None
        self.thread: threading.Thread | None = None
        self._lock = threading.Lock()

    def ensure_loop(self) -> asyncio.AbstractEventLoop:
        with self._lock:
            if self.loop is not None and self.loop.is_running():
                return self.loop
            loop = asyncio.new_event_loop()

            def _run() -> None:
                asyncio.set_event_loop(loop)
                loop.run_forever()

            self.thread = threading.Thread(
                target=_run, name="dyadlink-tts-loop", daemon=True
            )
            self.thread.start()
            self.loop = loop
            return loop


_MANAGER = _Manager()

# Connection state lives entirely on the loop thread — no cross-thread
# sharing except through coroutine submission.
_state: dict = {"ws": None, "session": None, "config_sent": False}


async def _close_connection() -> None:
    ws = _state.get("ws")
    session = _state.get("session")
    _state["ws"] = None
    _state["session"] = None
    _state["config_sent"] = False
    try:
        if ws is not None:
            await ws.close()
    except Exception:
        pass
    try:
        if session is not None:
            await session.close()
    except Exception:
        pass


async def _ensure_connection():
    ws = _state.get("ws")
    if ws is not None and not ws.closed:
        return ws
    await _close_connection()
    session = aiohttp.ClientSession(trust_env=True)
    try:
        ws = await session.ws_connect(
            f"{WSS_URL}&ConnectionId={connect_id()}"
            f"&Sec-MS-GEC={DRM.generate_sec_ms_gec()}"
            f"&Sec-MS-GEC-Version={SEC_MS_GEC_VERSION}",
            compress=15,
            headers=DRM.headers_with_muid(WSS_HEADERS),
            ssl=_SSL_CTX,
            timeout=aiohttp.ClientWSTimeout(ws_close=10.0),
        )
    except Exception:
        await session.close()
        raise
    _state["session"] = session
    _state["ws"] = ws
    _state["config_sent"] = False
    return ws


async def _send_config(ws) -> None:
    if _state.get("config_sent"):
        return
    await ws.send_str(
        f"X-Timestamp:{date_to_string()}\r\n"
        "Content-Type:application/json; charset=utf-8\r\n"
        "Path:speech.config\r\n\r\n"
        '{"context":{"synthesis":{"audio":{"metadataoptions":{'
        '"sentenceBoundaryEnabled":"false","wordBoundaryEnabled":"true"'
        "},"
        '"outputFormat":"audio-24khz-48kbitrate-mono-mp3"'
        "}}}}\r\n"
    )
    _state["config_sent"] = True


async def _round(ws, text: str, voice: str, rate: str) -> bytes:
    """One synthesis round on an open connection: SSML out, audio in."""
    await _send_config(ws)
    clean = remove_incompatible_characters(text)
    config = TTSConfig(
        voice=voice,
        rate=rate,
        volume="+0%",
        pitch="+0Hz",
        boundary="WordBoundary",
    )
    ssml = mkssml(config, escape(clean))
    await ws.send_str(
        ssml_headers_plus_data(connect_id(), date_to_string(), ssml)
    )
    audio = bytearray()
    got_audio = False
    async for received in ws:
        if received.type == aiohttp.WSMsgType.TEXT:
            parameters, _data = get_headers_and_data(
                received.data.encode("utf-8"),
                received.data.encode("utf-8").find(b"\r\n\r\n"),
            )
            path = parameters.get(b"Path")
            if path == b"turn.end":
                break
        elif received.type == aiohttp.WSMsgType.BINARY:
            if len(received.data) < 2:
                continue
            header_length = int.from_bytes(received.data[:2], "big")
            if header_length > len(received.data):
                continue
            parameters, payload = get_headers_and_data(
                received.data, header_length
            )
            if parameters.get(b"Path") == b"audio" and payload:
                audio.extend(payload)
                got_audio = True
        elif received.type in (
            aiohttp.WSMsgType.CLOSED,
            aiohttp.WSMsgType.CLOSE,
            aiohttp.WSMsgType.ERROR,
        ):
            raise PersistentTTSError("connection closed mid-round")
    if not got_audio or not audio:
        raise PersistentTTSError("no audio received")
    return bytes(audio)


# Serialize rounds: one connection means one round at a time. A plain
# asyncio.Lock created lazily on the loop thread keeps ordering strict.
_round_lock: dict[str, asyncio.Lock | None] = {"lock": None}


async def _synthesize_on_loop(text: str, voice: str, rate: str) -> bytes:
    lock = _round_lock.get("lock")
    if lock is None:
        lock = asyncio.Lock()
        _round_lock["lock"] = lock
    async with lock:
        try:
            ws = await asyncio.wait_for(_ensure_connection(), timeout=10)
            return await asyncio.wait_for(
                _round(ws, text, voice, rate), timeout=30
            )
        except Exception:
            # Never reuse a connection that errored mid-round: the frame
            # stream may be misaligned. Next call reconnects cleanly.
            await _close_connection()
            raise


def available() -> bool:
    return _AVAILABLE


def synthesize_persistent(
    text: str, voice: str, rate: str = "+0%", timeout: float = 35.0
) -> bytes:
    """Synthesise ``text`` over the shared connection (thread-safe).

    Raises on any failure — callers must treat this as a fast path only
    and fall back to the stock per-connection client.
    """
    if not _AVAILABLE:
        raise PersistentTTSError("edge-tts internals unavailable")
    loop = _MANAGER.ensure_loop()
    future = asyncio.run_coroutine_threadsafe(
        _synthesize_on_loop(text, voice, rate), loop
    )
    return future.result(timeout=timeout)


def prewarm() -> None:
    """Open the connection ahead of need so the first real round skips
    the handshake entirely. Fire-and-forget; failures are irrelevant."""
    if not _AVAILABLE:
        return
    try:
        loop = _MANAGER.ensure_loop()

        async def _warm() -> None:
            try:
                ws = await asyncio.wait_for(_ensure_connection(), timeout=10)
                await _send_config(ws)
            except Exception:
                await _close_connection()

        asyncio.run_coroutine_threadsafe(_warm(), loop)
    except Exception:
        pass
