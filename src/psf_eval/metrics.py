"""Reference-based transcript metrics."""
import re
from collections.abc import Sequence
_TOKEN_RE = re.compile(r"[^\\w']+", flags=re.UNICODE)

def normalize_tokens(text: str) -> list[str]:
    return _TOKEN_RE.sub(" ", text.casefold()).split()

def word_error_rate(reference: str, hypothesis: str) -> float:
    """WER = edit distance / reference word count; empty-reference non-empty-hypothesis is undefined."""
    ref, hyp = normalize_tokens(reference), normalize_tokens(hypothesis)
    if not ref:
        if not hyp: return 0.0
        raise ValueError("WER is undefined for a non-empty hypothesis and empty reference")
    previous = list(range(len(hyp) + 1))
    for i, word in enumerate(ref, 1):
        current = [i]
        for j, candidate in enumerate(hyp, 1):
            current.append(min(previous[j-1] + (word != candidate), previous[j] + 1, current[j-1] + 1))
        previous = current
    return previous[-1] / len(ref)

def timestamp_alignment_errors(segments: Sequence[dict]) -> list[str]:
    errors, previous_start = [], -1.0
    for index, segment in enumerate(segments):
        try: start, end = float(segment["start"]), float(segment["end"])
        except (KeyError, TypeError, ValueError):
            errors.append(f"segment[{index}]: start/end must be numeric"); continue
        if start < 0 or end <= start: errors.append(f"segment[{index}]: expected 0 <= start < end")
        if start < previous_start: errors.append(f"segment[{index}]: start timestamp is not monotonic")
        previous_start = start
    return errors
