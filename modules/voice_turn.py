"""Latency-optimised voice-call turn pipeline.

A spoken turn is ASR -> LLM reply -> TTS, run strictly serially in the
original implementation: the reply was generated non-streaming, then the
full reply text was synthesised in one edge_tts call. This module pipelines
the LLM+TTS stage instead:

- the reply streams in (``generate_reply_stream``);
- as soon as a sentence is complete it is handed to a background thread
  for speech synthesis while the rest of the reply is still generating;
- segments come back ordered, so playback is still natural.

For a two-sentence reply this starts synthesis of sentence one roughly when
the model has only written half the answer, cutting the LLM+TTS stage by
about the full-reply synthesis time.
"""

from __future__ import annotations

import re
import time
from concurrent.futures import Future, ThreadPoolExecutor
from typing import Callable, Iterable, TypeVar

T = TypeVar("T")

_POOL = ThreadPoolExecutor(max_workers=4, thread_name_prefix="dyadlink-voice")

# Sentence enders for the languages the companion speaks. Latin full stop
# is handled separately so abbreviations/decimals don't split early.
_CJK_ENDERS = "。！？!?…\n"
_SENT_RE = re.compile(r".*?(?:[。！？!?…]+|\n|\.(?=\s|$))", re.S)


def start_background(fn: Callable[[], T]) -> "Future[T]":
    """Run ``fn`` on the shared voice pool with the caller's contextvars
    (rate-limit token included) copied into the worker thread."""
    import contextvars

    ctx = contextvars.copy_context()
    return _POOL.submit(lambda: ctx.run(fn))


def pop_sentences(buf: str) -> "tuple[list[str], str]":
    """Split complete sentences off the front of ``buf``.

    Returns ``(sentences, remainder)``: every maximal leading chunk ending
    in a sentence ender, and whatever is left over. Kept purely functional
    so the streaming loop stays trivial to test.
    """
    sentences: list[str] = []
    rest = buf
    while rest:
        match = _SENT_RE.match(rest)
        if not match:
            break
        piece = match.group(0)
        # Guard against matching an empty/whitespace-only piece at a
        # newline or a lone ender — only emit when there's real content.
        if piece.strip():
            sentences.append(piece)
            rest = rest[len(piece):]
            continue
        rest = rest[len(piece):] if len(piece) else ""
    return sentences, rest


class PipelinedReply:
    def __init__(self) -> None:
        self.text = ""
        self.segments: list[bytes] = []
        self.total_tokens: int | None = None
        self.llm_ms = 0
        self.tts_ms = 0
        self.first_sentence_ms: int | None = None


def pipelined_voice_reply(
    token_stream: Iterable[str],
    synthesize: Callable[[str], bytes],
) -> PipelinedReply:
    """Consume streamed LLM tokens and synthesise sentence-by-sentence.

    ``token_stream`` yields content deltas (raising on API errors, exactly
    like ``generate_reply_stream``); ``synthesize`` turns one sentence into
    audio bytes (raising on failure). Injecting both keeps this testable
    without network access.
    """
    result = PipelinedReply()
    t0 = time.perf_counter()
    buf = ""
    pieces: list[str] = []
    futures: "list[tuple[int, Future[bytes]]]" = []

    def _submit(sentence: str) -> None:
        idx = len(futures)
        clean = sentence.strip()
        if not clean:
            return
        futures.append((idx, start_background(lambda: synthesize(clean))))

    for delta in token_stream:
        if not delta:
            continue
        pieces.append(delta)
        buf += delta
        sentences, buf = pop_sentences(buf)
        for sentence in sentences:
            if result.first_sentence_ms is None:
                result.first_sentence_ms = int((time.perf_counter() - t0) * 1000)
            _submit(sentence)

    if buf.strip():
        _submit(buf)
    result.text = "".join(pieces).strip()
    result.llm_ms = int((time.perf_counter() - t0) * 1000)

    tts_start = time.perf_counter()
    segments: "list[bytes]" = []
    for _idx, future in futures:
        try:
            audio = future.result(timeout=60)
        except Exception:
            continue
        if audio:
            segments.append(audio)
    result.segments = segments
    result.tts_ms = int((time.perf_counter() - t0) * 1000)
    return result


# ---------------------------------------------------------------------------
# Progressive voice turns
#
# The LLM+TTS pipeline runs on a background thread while the browser polls
# with lightweight pings (only while it waits for the reply). Each ping
# rerun drains newly finished audio segments and pushes them to the call
# UI, so the first sentence starts playing roughly when the model finishes
# writing it instead of after the whole reply is synthesized.
# ---------------------------------------------------------------------------

import threading

_TURNS_LOCK = threading.Lock()
_ACTIVE_TURNS: "dict[str, VoiceTurnState]" = {}


class VoiceTurnState:
    """Thread-safe progress of one asynchronous voice turn."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.segments: list[bytes] = []
        self.text = ""
        self.final_text: str | None = None
        self.error: Exception | None = None
        self.total_tokens: int | None = None
        self.llm_ms = 0
        self.tts_ms = 0
        self.done = False

    def snapshot(self) -> dict:
        with self.lock:
            return {
                "segments": list(self.segments),
                "text": self.text,
                "final_text": self.final_text,
                "error": self.error,
                "total_tokens": self.total_tokens,
                "llm_ms": self.llm_ms,
                "tts_ms": self.tts_ms,
                "done": self.done,
            }


def register_turn(turn_key: str) -> VoiceTurnState:
    state = VoiceTurnState()
    with _TURNS_LOCK:
        _ACTIVE_TURNS[turn_key] = state
    return state


def get_turn(turn_key: str) -> "VoiceTurnState | None":
    with _TURNS_LOCK:
        return _ACTIVE_TURNS.get(turn_key)


def drop_turn(turn_key: str) -> None:
    with _TURNS_LOCK:
        _ACTIVE_TURNS.pop(turn_key, None)


def run_voice_turn(
    state: VoiceTurnState,
    token_stream: Iterable[str],
    synthesize: Callable[[str], bytes],
    meta: "dict | None" = None,
) -> None:
    """Background worker: stream the reply, publish segments as they land.

    Mirrors ``pipelined_voice_reply`` but progressive — every finished
    segment is appended to ``state`` the moment its synthesis completes
    (in sentence order, even mid-generation), and the accumulated text is
    visible throughout, so browser-side ping reruns can start playback
    while the model is still writing later sentences.
    """
    t0 = time.perf_counter()
    buf = ""
    pieces: list[str] = []
    futures: "list[Future[bytes]]" = []
    next_emit = 0
    emit_lock = threading.Lock()

    def _emit_ready(block: bool = False) -> None:
        # Publish finished segments in sentence order. Driven by synthesis
        # completion callbacks, so a sentence lands the moment its audio is
        # ready — even while the model is mid-token on a later sentence.
        nonlocal next_emit
        with emit_lock:
            while next_emit < len(futures):
                future = futures[next_emit]
                if not block and not future.done():
                    break
                try:
                    audio = future.result(timeout=60 if block else 0)
                except Exception:
                    audio = b""
                if audio:
                    with state.lock:
                        state.segments.append(audio)
                next_emit += 1

    def _submit(sentence: str) -> None:
        clean = sentence.strip()
        if not clean:
            return
        future = start_background(lambda: synthesize(clean))
        with emit_lock:
            futures.append(future)
        # Registered OUTSIDE the lock: add_done_callback on an already
        # finished future fires the callback inline in this thread, and
        # _emit_ready needs emit_lock — registering inside would deadlock.
        # Correctness holds either way because the trailing blocking emit
        # flushes all futures in order.
        future.add_done_callback(lambda _f: _emit_ready())

    # First-audio latency is dominated by how much text must exist before
    # the first synthesis can start. Sentences are the natural unit — but
    # the very first segment may be cut at a clause ender (，、,；;) once a
    # minimal phrase exists, because Chinese clause-final prosody survives
    # the cut and playback gaps between segments are tiny. Later segments
    # stay sentence-sized for natural intonation.
    clause_enders = "，、,；;"
    first_cut_done = False
    min_clause_chars = 8

    def _submit_first_clause() -> None:
        nonlocal buf, first_cut_done
        if first_cut_done or futures:
            return
        for pos, ch in enumerate(buf):
            if ch in clause_enders and pos + 1 >= min_clause_chars:
                head = buf[: pos + 1]
                if head.strip():
                    _submit(head)
                    buf = buf[pos + 1 :]
                    first_cut_done = True
                    return

    try:
        for delta in token_stream:
            if not delta:
                continue
            pieces.append(delta)
            buf += delta
            sentences, buf = pop_sentences(buf)
            for sentence in sentences:
                first_cut_done = True
                _submit(sentence)
            _submit_first_clause()
            with state.lock:
                state.text = "".join(pieces).strip()
        if buf.strip():
            _submit(buf)
        full_text = "".join(pieces).strip()
        llm_ms = int((time.perf_counter() - t0) * 1000)
        _emit_ready(block=True)

        with state.lock:
            state.text = full_text
            state.final_text = full_text
            state.llm_ms = llm_ms
            state.tts_ms = int((time.perf_counter() - t0) * 1000)
            if meta is not None and type(meta.get("total_tokens")) is int:
                state.total_tokens = meta["total_tokens"]
            state.done = True
    except Exception as error:  # surfaced to the caller via the snapshot
        _emit_ready(block=False)
        with state.lock:
            state.error = error
            state.done = True


# ---------------------------------------------------------------------------
# Speculative ASR cache
#
# The browser uploads the utterance clip the moment silence crosses 500ms —
# well before the 1000ms turn-end cutoff — because trailing silence is
# trimmed from the clip either way and the content cannot change anymore.
# Transcription therefore runs during the remaining silence window instead
# of after it, hiding most of the server-ASR latency. Entries expire fast;
# a speculative clip whose speech resumes simply never gets claimed.
# ---------------------------------------------------------------------------

_SPEC_LOCK = threading.Lock()
_SPEC_CACHE: "dict[str, dict]" = {}
_SPEC_TTL_SECONDS = 60.0


def start_speculative_asr(key: str, audio_bytes: bytes, transcribe) -> None:
    """Begin transcribing a speculative clip on the voice pool.

    ``transcribe`` is a zero-arg callable performing the ASR (closure over
    the api key); its Future is stored alongside the raw bytes so a failed
    speculation can be retried synchronously when claimed.
    """
    future = start_background(transcribe)
    now = time.time()
    with _SPEC_LOCK:
        # Prune expired entries on insert — the cache stays tiny.
        for stale in [k for k, v in _SPEC_CACHE.items() if now - v["at"] > _SPEC_TTL_SECONDS]:
            _SPEC_CACHE.pop(stale, None)
        _SPEC_CACHE[key] = {"future": future, "audio": audio_bytes, "at": now}


def claim_speculative_asr(key: str) -> "dict | None":
    """Pop a speculative entry (one-shot) for the final utterance."""
    with _SPEC_LOCK:
        return _SPEC_CACHE.pop(key, None)


def drop_speculative_asr(key: str) -> None:
    with _SPEC_LOCK:
        _SPEC_CACHE.pop(key, None)

