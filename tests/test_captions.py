import pytest

from psf_eval.captions import validate_caption_cues, validate_word_timings


def test_valid_word_timing_passes():
    words = [
        {"text": "Hello", "start": 0.1, "end": 0.5},
        {"text": "world.", "start": 0.51, "end": 0.9},
    ]
    assert validate_word_timings(words, 2.0) == []


@pytest.mark.parametrize(
    "words,expected",
    [
        ([{"text": "x", "start": -0.1, "end": 0.2}], "expected 0 <= start < end"),
        ([{"text": "x", "start": 0.5, "end": 0.4}], "expected 0 <= start < end"),
        ([{"text": "x", "start": 0.2, "end": 1.2}], "end exceeds media duration"),
        ([{"text": "x", "start": float("nan"), "end": 0.4}], "must be finite"),
        ([{"text": " ", "start": 0.1, "end": 0.2}], "non-empty string"),
    ],
)
def test_invalid_word_timing_is_reported(words, expected):
    assert any(expected in error for error in validate_word_timings(words, 1.0))


def test_non_monotonic_word_starts_are_reported():
    words = [
        {"text": "first", "start": 0.5, "end": 0.7},
        {"text": "second", "start": 0.2, "end": 0.4},
    ]
    assert any("not monotonic" in error for error in validate_word_timings(words, 1.0))


def test_valid_caption_cues_pass():
    cues = [
        {"text": "Hello there.", "start": 0.0, "end": 1.0},
        {"text": "Welcome back.", "start": 1.0, "end": 2.0},
    ]
    assert validate_caption_cues(cues, 2.0) == []


def test_caption_cue_flags_overlap_and_reading_speed():
    cues = [
        {"text": "This is a very long caption that should exceed the configured reading speed.", "start": 0.0, "end": 0.2},
        {"text": "Overlap", "start": 0.1, "end": 0.8},
    ]
    errors = validate_caption_cues(cues, 1.0)
    assert any("reading speed" in error for error in errors)
    assert any("overlap" in error for error in errors)


def test_caption_cue_flags_line_geometry():
    cues = [{"text": "one\ntwo\nthree", "start": 0.0, "end": 2.0}]
    errors = validate_caption_cues(cues, 3.0)
    assert any("line count" in error for error in errors)
