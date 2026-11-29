"""Tests for the wordfreq package: counting helpers, CLI behaviour, and `python -m wordfreq`."""

from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path

import pytest

from wordfreq.cli import count_words, format_table, main

REPO_ROOT = Path(__file__).resolve().parent.parent


def _write_sample(tmp_path: Path, text: str, name: str = "sample.txt") -> str:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return str(path)


def _feed_stdin(monkeypatch: pytest.MonkeyPatch, text: str) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO(text))


def test_count_words_basic_ranking() -> None:
    text = "Apple banana apple, cherry! Banana apple."
    assert count_words(text) == [("apple", 3), ("banana", 2), ("cherry", 1)]


def test_format_table_tsv() -> None:
    assert format_table([("apple", 3), ("banana", 2)]) == "apple\t3\nbanana\t2"


def test_cli_top_and_min_len(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("to be or not to be that is the question", encoding="utf-8")
    rc = main([str(sample), "--min-len", "3", "--top", "2"])
    assert rc == 0
    out = capsys.readouterr().out
    assert out.strip().splitlines() == ["not\t1", "question\t1"]


# --- count_words unit tests ---


def test_count_words_tie_breaks_alphabetically() -> None:
    assert count_words("pear apple mango apple pear mango") == [
        ("apple", 2),
        ("mango", 2),
        ("pear", 2),
    ]


def test_count_words_orders_by_count_before_word() -> None:
    assert count_words("zeta alpha beta beta") == [
        ("beta", 2),
        ("alpha", 1),
        ("zeta", 1),
    ]


def test_count_words_tokens_are_ascii_alphanumeric() -> None:
    # Non-ASCII letters and punctuation split tokens; only [A-Za-z0-9]+ counts.
    assert count_words("café 42 foo_bar") == [
        ("42", 1),
        ("bar", 1),
        ("caf", 1),
        ("foo", 1),
    ]


def test_count_words_lowercases_by_default() -> None:
    assert count_words("Apple APPLE apple") == [("apple", 3)]


def test_count_words_preserves_case_when_ignore_case_false() -> None:
    assert count_words("Apple apple APPLE", ignore_case=False) == [
        ("APPLE", 1),
        ("Apple", 1),
        ("apple", 1),
    ]


def test_count_words_min_len_filters_short_words() -> None:
    assert count_words("a bb ccc bb", min_len=2) == [("bb", 2), ("ccc", 1)]


def test_count_words_top_limits_rows_after_sorting() -> None:
    assert count_words("a a b b c", top=2) == [("a", 2), ("b", 2)]


def test_count_words_top_zero_returns_no_rows() -> None:
    assert count_words("a b", top=0) == []


def test_count_words_empty_text_returns_empty_list() -> None:
    assert count_words("") == []


def test_count_words_rejects_min_len_below_one() -> None:
    with pytest.raises(ValueError, match=r"^min_len must be >= 1$"):
        count_words("a", min_len=0)


def test_count_words_rejects_negative_top() -> None:
    with pytest.raises(ValueError, match=r"^top must be >= 0$"):
        count_words("a", top=-1)


def test_format_table_empty_input_returns_empty_string() -> None:
    assert format_table([]) == ""


# --- main() CLI tests ---


def test_cli_reads_stdin_when_no_path(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "b a\na\n")
    assert main([]) == 0
    assert capsys.readouterr().out == "a\t2\nb\t1\n"


def test_cli_reads_stdin_when_path_is_dash(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "b a\na\n")
    assert main(["-"]) == 0
    assert capsys.readouterr().out == "a\t2\nb\t1\n"


def test_cli_empty_stdin_writes_nothing(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "")
    assert main([]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_cli_tie_breaking_in_output(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "beta alpha gamma alpha beta")
    assert main([sample]) == 0
    assert capsys.readouterr().out == "alpha\t2\nbeta\t2\ngamma\t1\n"


def test_cli_default_counts_are_case_insensitive(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "Apple apple APPLE")
    assert main([sample]) == 0
    assert capsys.readouterr().out == "apple\t3\n"


def test_cli_case_sensitive_keeps_variants_separate(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "Apple apple APPLE")
    assert main([sample, "--case-sensitive"]) == 0
    assert capsys.readouterr().out == "APPLE\t1\nApple\t1\napple\t1\n"


def test_cli_case_sensitive_applies_to_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "Apple apple")
    assert main(["--case-sensitive"]) == 0
    assert capsys.readouterr().out == "Apple\t1\napple\t1\n"


def test_cli_tsv_output_ends_with_single_newline(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "x x y")
    assert main([sample]) == 0
    out = capsys.readouterr().out
    assert out == "x\t2\ny\t1\n"
    assert not out.endswith("\n\n")


def test_cli_empty_tsv_writes_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "   \n  \n")
    assert main([sample]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_cli_top_zero_succeeds_with_no_rows(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "a b c")
    assert main([sample, "--top", "0"]) == 0
    assert capsys.readouterr().out == ""


def test_cli_json_output_is_array_with_trailing_newline(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "b a a")
    assert main([sample, "--json"]) == 0
    out = capsys.readouterr().out
    assert out == '[{"word": "a", "count": 2}, {"word": "b", "count": 1}]\n'
    assert json.loads(out) == [{"word": "a", "count": 2}, {"word": "b", "count": 1}]


def test_cli_json_empty_input_prints_empty_array(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "")
    assert main(["--json"]) == 0
    assert capsys.readouterr().out == "[]\n"


def test_cli_json_top_zero_prints_empty_array(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = _write_sample(tmp_path, "a b c")
    assert main([sample, "--json", "--top", "0"]) == 0
    assert capsys.readouterr().out == "[]\n"


@pytest.mark.parametrize(
    "extra_args",
    [
        ["--top", "-1"],
        ["--top", "abc"],
        ["--min-len", "0"],
        ["--min-len", "-3"],
        ["--min-len", "x"],
    ],
)
def test_cli_rejects_invalid_arguments_with_exit_2(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    extra_args: list[str],
) -> None:
    sample = _write_sample(tmp_path, "a b c")
    assert main([sample, *extra_args]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err != ""


def test_cli_missing_file_exits_2_with_stderr(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    missing = str(tmp_path / "does-not-exist.txt")
    assert main([missing]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "cannot read" in captured.err


# --- `python -m wordfreq` tests ---


def _run_module(
    args: list[str], stdin_text: str = ""
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *args],
        input=stdin_text,
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        check=False,
    )


def test_python_m_wordfreq_reads_stdin_by_default() -> None:
    result = _run_module(["--json"], stdin_text="b a a")
    assert result.returncode == 0
    assert result.stdout == '[{"word": "a", "count": 2}, {"word": "b", "count": 1}]\n'
    assert result.stderr == ""


def test_python_m_wordfreq_tsv_ends_with_single_newline() -> None:
    result = _run_module([], stdin_text="x x y")
    assert result.returncode == 0
    assert result.stdout == "x\t2\ny\t1\n"


def test_python_m_wordfreq_reads_positional_path(tmp_path: Path) -> None:
    sample = _write_sample(tmp_path, "one two two")
    result = _run_module([sample, "--top", "1"])
    assert result.returncode == 0
    assert result.stdout == "two\t2\n"


def test_python_m_wordfreq_missing_file_exits_2(tmp_path: Path) -> None:
    missing = str(tmp_path / "does-not-exist.txt")
    result = _run_module([missing])
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr != ""


def test_python_m_wordfreq_invalid_argument_exits_2() -> None:
    result = _run_module(["--top", "-1"], stdin_text="a b")
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr != ""
