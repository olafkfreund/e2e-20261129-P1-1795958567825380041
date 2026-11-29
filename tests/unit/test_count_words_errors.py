# Criterion (AC#1): count_words raises ValueError('min_len must be >= 1') when min_len < 1,
# raises ValueError('top must be >= 0') when top < 0, and accepts top=0.
import pytest

from wordfreq.cli import count_words


SAMPLE_TEXT = "the quick brown fox jumps over the lazy dog"


@pytest.mark.parametrize("min_len", [0, -1], ids=["zero", "negative"])
def test_count_words_min_len_below_one_raises_value_error(min_len):
    with pytest.raises(ValueError) as exc_info:
        count_words(SAMPLE_TEXT, min_len=min_len)
    assert str(exc_info.value) == "min_len must be >= 1"


@pytest.mark.parametrize("top", [-1, -10], ids=["minus_one", "minus_ten"])
def test_count_words_top_negative_raises_value_error(top):
    with pytest.raises(ValueError) as exc_info:
        count_words(SAMPLE_TEXT, top=top)
    assert str(exc_info.value) == "top must be >= 0"


def test_count_words_top_zero_is_accepted():
    # top=0 is a valid boundary value: the call must complete without raising.
    count_words(SAMPLE_TEXT, top=0)
