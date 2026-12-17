"""Pre-send PII detection.

The consent page asks visitors not to type names, phone numbers or
addresses — but a reminder is not a control. This module is the control:
before text leaves the device for DeepSeek, we pattern-match common
sensitive identifiers and ask the visitor to confirm or edit first.

Deliberately conservative: a false positive costs one extra click, a
false negative leaks personal data to a third-party API.
"""

from __future__ import annotations

import re
import unicodedata

_PHONE = re.compile(
    r"(?<!\d)(?:\+?\d{1,3}[- ]?)?(?:1[3-9]\d{9}|"  # 11-digit mobile
    r"[2-9]\d{3}[- ]?\d{4}|"                        # HK-style 8 digit
    r"09\d{2}[- ]?\d{3}[- ]?\d{3}|"                 # 10-digit mobile
    r"\d{3}[- ]\d{3,4}[- ]\d{4})(?!\d)"             # generic formatted
)
_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b", re.IGNORECASE)
_ID_CARD = re.compile(
    r"(?<![\dA-Za-z])(?:\d{17}[\dXx]|[A-Z]{1,2}\d{6,9})(?![\dA-Za-z])"
)
_BANK = re.compile(r"(?<!\d)\d{16,19}(?!\d)")
_ADDRESS = re.compile(
    r"(?:我家|住址|地址|家裡|家里).{0,10}(?:路|街|號|号|樓|楼|室|棟|栋)|"
    r"\d{1,4}\s?(?:號|号).{0,6}(?:樓|楼|室)|"
    r"\b(?:my address is|i live at)\b",
    re.IGNORECASE,
)

_KINDS = (
    ("phone", _PHONE),
    ("email", _EMAIL),
    ("id_card", _ID_CARD),
    ("bank", _BANK),
    ("address", _ADDRESS),
)


def detect_pii(text: str) -> list[str]:
    """Return the kinds of sensitive identifiers found in ``text``."""
    normalized = unicodedata.normalize("NFKC", text or "")
    return [kind for kind, pattern in _KINDS if pattern.search(normalized)]
