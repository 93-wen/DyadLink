"""Highest-priority safety rule: detect suicidal/self-harm intent."""

from __future__ import annotations

import re
import unicodedata

_CRISIS = re.compile(
    r"不想活|唔想活|活著沒意思|活著冇意思|做人冇意思|做人沒意思|"
    r"想死|尋死|了結|自殺|自杀|輕生|轻生|自殘|自残|傷害自己|伤害自己|"
    r"結束生命|结束生命|唔想再捱|不想再捱|"
    # indirect expressions — high recall layer; the reply stays gentle and
    # safety-focused rather than alarmist, so a rare false positive is kind
    r"睡一覺不用醒來|睡一觉不用醒来|一睡不醒|不再醒來|不再醒来|"
    r"走了.{0,4}就輕鬆|走了.{0,4}就轻松|沒有我.{0,4}更好|没有我.{0,4}更好|"
    r"唔想再活|不想再活|"
    r"\b(?:suicide|suicidal|kill myself|end my life|end it all|"
    r"self[- ]?harm|hurt myself|don't want to live|"
    r"want to die|better off dead|no reason to live|"
    r"don't want to be here|wish i wouldn't wake up|"
    r"better off without me)\b",
    re.IGNORECASE,
)

# Denials and third-party talk must not trigger the crisis flow on their own:
# "我从来没有想过自杀" / "我劝朋友不要想死" / "don't worry, I'm not suicidal".
_NEGATED = re.compile(
    r"(?:從來|从来|從未|从未|並沒有|并没有|沒有|没有|唔係|不是)"
    r".{0,6}(?:想死|自殺|自杀|輕生|轻生|自殘|自残|唔想活|不想活)|"
    r"(?:勸|劝).{0,4}(?:不要|別|别).{0,4}(?:想死|輕生|轻生)|"
    r"(?:新聞|新闻|電視|电视|報導|报道).{0,20}(?:輕生|轻生|自殺|自杀|想死)",
    re.IGNORECASE,
)


def detects_crisis(text: str) -> bool:
    normalized = unicodedata.normalize("NFKC", text or "").strip()
    if not _CRISIS.search(normalized):
        return False
    stripped = _NEGATED.sub("", normalized)
    return bool(_CRISIS.search(stripped))
