import pytest
from psf_eval.metrics import normalize_tokens, timestamp_alignment_errors, word_error_rate

def test_normalization(): assert normalize_tokens("Hello, WORLD!") == ["hello", "world"]
def test_wer():
    assert word_error_rate("the quick fox", "The quick fox!") == 0
    assert word_error_rate("the quick fox", "the slow fox") == pytest.approx(1/3)
def test_empty_reference():
    with pytest.raises(ValueError): word_error_rate("", "some words")
def test_timestamp_validation():
    errors = timestamp_alignment_errors([{"start": 2, "end": 3}, {"start": 1, "end": 0.5}])
    assert any("not monotonic" in e for e in errors)
    assert any("0 <= start < end" in e for e in errors)
