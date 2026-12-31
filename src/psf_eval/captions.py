"""Validation helpers for word timings and rendered subtitle cue contracts."""
from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any


def validate_word_timings(
    words: Sequence[dict[str, Any]],
    duration_seconds: float,
    *,
    end_tolerance_seconds: float = 0.05,
) -> list[str]:
    """Validate word-level ASR/alignment records without guessing missing times."""
    errors: list[str] = []
    if not math.isfinite(duration_seconds) or duration_seconds <= 0:
        return ["duration_seconds must be finite and greater than zero"]

    previous_start = -1.0
    for index, word in enumerate(words):
        label = f"word[{index}]"
        if not isinstance(word, dict):
            errors.append(f"{label}: expected an object")
            continue
        text = word.get("text")
        if not isinstance(text, str) or not text.strip():
            errors.append(f"{label}: text must be a non-empty string")
        try:
            start, end = float(word["start"]), float(word["end"])
        except (KeyError, TypeError, ValueError):
            errors.append(f"{label}: start/end must be numeric")
            continue
        if not math.isfinite(start) or not math.isfinite(end):
            errors.append(f"{label}: start/end must be finite")
            continue
        if start < 0 or end <= start:
            errors.append(f"{label}: expected 0 <= start < end")
        if start < previous_start:
            errors.append(f"{label}: start timestamp is not monotonic")
        if end > duration_seconds + end_tolerance_seconds:
            errors.append(f"{label}: end exceeds media duration")
        previous_start = start
    return errors


def validate_caption_cues(
    cues: Sequence[dict[str, Any]],
    duration_seconds: float,
    *,
    max_chars_per_line: int = 42,
    max_lines: int = 2,
    max_characters_per_second: float = 20.0,
) -> list[str]:
    """Check basic subtitle timing, line geometry and reading-speed constraints."""
    errors: list[str] = []
    if not math.isfinite(duration_seconds) or duration_seconds <= 0:
        return ["duration_seconds must be finite and greater than zero"]
    if max_chars_per_line < 1 or max_lines < 1 or max_characters_per_second <= 0:
        return ["caption limits must be positive"]

    previous_end = -1.0
    for index, cue in enumerate(cues):
        label = f"cue[{index}]"
        if not isinstance(cue, dict):
            errors.append(f"{label}: expected an object")
            continue
        text = cue.get("text")
        if not isinstance(text, str) or not text.strip():
            errors.append(f"{label}: text must be a non-empty string")
            continue
        try:
            start, end = float(cue["start"]), float(cue["end"])
        except (KeyError, TypeError, ValueError):
            errors.append(f"{label}: start/end must be numeric")
            continue
        if not math.isfinite(start) or not math.isfinite(end):
            errors.append(f"{label}: start/end must be finite")
            continue
        if start < 0 or end <= start:
            errors.append(f"{label}: expected 0 <= start < end")
        if start < previous_end:
            errors.append(f"{label}: cues overlap or are out of order")
        if end > duration_seconds + 0.05:
            errors.append(f"{label}: end exceeds media duration")
        lines = text.splitlines() or [text]
        if len(lines) > max_lines:
            errors.append(f"{label}: exceeds maximum line count")
        if any(len(line) > max_chars_per_line for line in lines):
            errors.append(f"{label}: line exceeds maximum character count")
        if end > start:
            cps = len(text.replace("\n", "")) / (end - start)
            if cps > max_characters_per_second:
                errors.append(f"{label}: reading speed exceeds configured limit")
        previous_end = end
    return errors
