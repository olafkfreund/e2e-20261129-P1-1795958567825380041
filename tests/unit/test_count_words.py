# Criterion (AC#1): count_words extracts tokens, lowercases by default,
# preserves case, filters by min_len, and sorts by (-count, word).
#
# Expected return shape assumed here: a list of (word, count) tuples,
# ordered by (-count, word), truncated to `top` entries when given.

import pytest

from wordfreq.cli import count_words


def test_count_words_extracts_alnum_tokens_only():
    result = count_words("hello, world! 123 foo_bar", min_len=1)

    words = {word for word, _ in result}
    assert words == {"hello", "world", "123", "foo", "bar"}


@pytest.mark.parametrize(
    "text,expected_words",
    [
        ("Apple apple APPLE", {"apple"}),
        ("MiXeD CaSe TOKENS", {"mixed", "case", "tokens"}),
    ],
    ids=["all_same_word_different_case", "mixed_case_tokens"],
)
def test_count_words_lowercases_by_default(text, expected_words):
    result = count_words(text, min_len=1)

    words = {word for word, _ in result}
    assert words == expected_words


def test_count_words_lowercase_default_merges_case_variants_into_one_count():
    result = count_words("Apple apple APPLE", min_len=1)

    assert dict(result) == {"apple": 3}


def test_count_words_preserves_case_when_ignore_case_false():
    result = count_words("Apple apple APPLE", ignore_case=False, min_len=1)

    assert dict(result) == {"Apple": 1, "apple": 1, "APPLE": 1}


def test_count_words_filters_tokens_shorter_than_min_len():
    result = count_words("a an the cat", min_len=3)

    words = [word for word, _ in result]
    assert sorted(words) == ["cat", "the"]


def test_count_words_min_len_keeps_tokens_equal_to_min_len():
    result = count_words("ab abc abcd", min_len=3)

    words = {word for word, _ in result}
    assert words == {"abc", "abcd"}


def test_count_words_sorts_by_count_descending():
    result = count_words("b a b c a b", min_len=1)

    assert [word for word, _ in result] == ["b", "a", "c"]


def test_count_words_breaks_count_ties_alphabetically():
    result = count_words("zeta alpha", min_len=1)

    assert [word for word, _ in result] == ["alpha", "zeta"]


def test_count_words_top_truncates_sorted_result():
    result = count_words("b a b c a b", min_len=1, top=2)

    assert result == [("b", 3), ("a", 2)]
