"""Server-side provisioning of the on-device ASR bundle.

The browser-side recognizer (sherpa-onnx WebAssembly + Dolphin multilingual
model — Mandarin, Cantonese and 38 other Eastern languages) is far too large
to commit to git (~117 MB uncompressed), so the app host downloads the
prebuilt release tarball once, extracts the runtime files into ``static/asr/``
and lets Streamlit's static file serving hand them to the browser. The model
then lives in the visitor's browser cache and every utterance can be
transcribed without the audio ever leaving the device.

Design notes:

* The download runs on a daemon thread — app startup never blocks on it.
* Extraction is atomic-ish: files land in a staging dir and are renamed
  into place only when complete; a ``.done`` marker is the readiness flag
  (and what the component probes over HTTP).
* Failure is silent by design: on-device ASR is a progressive enhancement.
  When the bundle is missing the voice pipeline simply keeps using the
  server-side ASR the consent page already describes.
"""

from __future__ import annotations

import io
import tarfile
import threading
import time
import urllib.request
from pathlib import Path

_BUNDLE_URL = (
    "https://github.com/k2-fsa/sherpa-onnx/releases/download/v1.12.31/"
    "sherpa-onnx-wasm-simd-1.12.31-vad-asr-multi_lang-dolphin_ctc.tar.bz2"
)
_STATIC_DIR = Path(__file__).resolve().parents[1] / "static" / "asr"
_DONE_MARKER = ".done"

# Only the runtime files — the tarball also carries a demo page and the
# VAD wrapper, which we do not serve (the component has its own VAD).
_WANTED = {
    "sherpa-onnx-asr.js",
    "sherpa-onnx-wasm-main-vad-asr.js",
    "sherpa-onnx-wasm-main-vad-asr.wasm",
    "sherpa-onnx-wasm-main-vad-asr.data",
}

_download_started = False
_download_lock = threading.Lock()
last_error: str | None = None


def bundle_ready() -> bool:
    return (_STATIC_DIR / _DONE_MARKER).exists()


def bundle_state() -> str:
    """'ready' | 'downloading' | 'not_started' | 'failed'"""
    if bundle_ready():
        return "ready"
    if last_error:
        return "failed"
    return "downloading" if _download_started else "not_started"


def _extract(stream: io.BytesIO) -> None:
    staging = _STATIC_DIR.parent / "asr-staging"
    staging.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=stream, mode="r:bz2") as tar:
        for member in tar:
            name = Path(member.name).name
            if name in _WANTED and member.isfile():
                source = tar.extractfile(member)
                if source is None:
                    continue
                (staging / name).write_bytes(source.read())
    _STATIC_DIR.mkdir(parents=True, exist_ok=True)
    for file in staging.iterdir():
        target = _STATIC_DIR / file.name
        file.replace(target)
    (_STATIC_DIR / _DONE_MARKER).write_text(str(time.time()), encoding="utf-8")
    try:
        for leftover in staging.iterdir():
            leftover.unlink()
        staging.rmdir()
    except OSError:
        pass


def _download() -> None:
    global last_error
    try:
        request = urllib.request.Request(
            _BUNDLE_URL, headers={"User-Agent": "dyadlink-asr-bootstrap"}
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            payload = response.read()
        _extract(io.BytesIO(payload))
        last_error = None
    except Exception as error:  # network, disk, corrupt tarball — all non-fatal
        last_error = f"{type(error).__name__}: {error}"


def ensure_bundle_async() -> None:
    """Kick off the one-time download in the background (idempotent)."""
    global _download_started
    if bundle_ready():
        return
    with _download_lock:
        if _download_started:
            return
        _download_started = True
    thread = threading.Thread(target=_download, daemon=True, name="asr-bundle")
    thread.start()


def reset_for_tests() -> None:
    global _download_started, last_error
    _download_started = False
    last_error = None
