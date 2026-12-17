"""Tests for the streaming voice-reply pipeline (modules/voice_turn.py)."""

import time

from modules.voice_turn import pipelined_voice_reply, pop_sentences


def test_pop_sentences_cjk_enders() -> None:
    sentences, rest = pop_sentences("你好呀。今天怎麼樣？還")
    assert sentences == ["你好呀。", "今天怎麼樣？"]
    assert rest == "還"


def test_pop_sentences_incomplete() -> None:
    sentences, rest = pop_sentences("還沒說完")
    assert sentences == []
    assert rest == "還沒說完"


def test_pop_sentences_latin_stop_needs_boundary() -> None:
    sentences, _rest = pop_sentences("Hi there. How are")
    assert sentences == ["Hi there."]
    # Decimals/abbreviations must not split early.
    sentences, _rest = pop_sentences("3.5 cm")
    assert sentences == []


def test_pipelined_reply_overlaps_tts_with_generation() -> None:
    def stream():
        yield "第一句。"
        time.sleep(0.3)
        yield "第二句。"

    def tts(text: str) -> bytes:
        time.sleep(0.2)
        return b"audio:" + text.encode("utf-8")

    start = time.perf_counter()
    result = pipelined_voice_reply(stream(), tts)
    elapsed = time.perf_counter() - start

    assert result.text == "第一句。第二句。"
    assert len(result.segments) == 2
    # Serial would cost 0.3+0.2+0.2 = 0.7s; the first sentence's synthesis
    # hides inside the remaining generation time.
    assert elapsed < 0.65
    assert result.first_sentence_ms is not None
    assert result.llm_ms >= 300


def test_pipelined_reply_flushes_trailing_incomplete_sentence() -> None:
    result = pipelined_voice_reply(iter(["沒有句號的结尾"]), lambda t: b"x")
    assert result.text == "沒有句號的结尾"
    assert len(result.segments) == 1


def test_pipelined_reply_skips_failed_segments() -> None:
    def flaky(text: str) -> bytes:
        if "二" in text:
            raise RuntimeError("tts unavailable")
        return b"ok"

    result = pipelined_voice_reply(iter(["第一句。", "第二句。"]), flaky)
    assert len(result.segments) == 1


def test_pipelined_reply_empty_stream() -> None:
    result = pipelined_voice_reply(iter([]), lambda t: b"x")
    assert result.text == ""
    assert result.segments == []


def test_run_voice_turn_publishes_segments_mid_generation() -> None:
    """The core progressive-delivery guarantee: sentence one's audio is
    visible in the turn state while the model is still writing later
    sentences — this is what lets playback start inside the latency budget."""
    import threading

    from modules.voice_turn import register_turn, run_voice_turn

    def stream():
        yield "第一句。"
        time.sleep(0.6)
        yield "第二句。"

    def tts(text: str) -> bytes:
        time.sleep(0.2)
        return b"audio:" + text.encode("utf-8")

    state = register_turn("test-progressive")
    worker = threading.Thread(target=run_voice_turn, args=(state, stream(), tts))
    worker.start()
    time.sleep(0.4)
    mid = state.snapshot()
    worker.join()
    final = state.snapshot()

    assert len(mid["segments"]) == 1
    assert not mid["done"]
    assert len(final["segments"]) == 2
    assert final["done"]
    assert final["final_text"] == "第一句。第二句。"


def test_run_voice_turn_surfaces_stream_errors() -> None:
    import threading

    from modules.voice_turn import register_turn, run_voice_turn

    def failing_stream():
        yield "半句"
        raise RuntimeError("connection lost")

    state = register_turn("test-error")
    worker = threading.Thread(
        target=run_voice_turn, args=(state, failing_stream(), lambda t: b"x")
    )
    worker.start()
    worker.join()
    snap = state.snapshot()
    assert snap["done"]
    assert snap["error"] is not None
