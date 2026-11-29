# AC#3: main reads stdin by default, honors options, final newline on TSV/--json,
# nothing for empty TSV.
import io
import json
import sys

import pytest

from wordfreq.cli import main


SAMPLE_TEXT = "The cat and the dog. The bird a an"


@pytest.fixture
def stdin_with(monkeypatch):
    def _set(text):
        monkeypatch.setattr(sys, "stdin", io.StringIO(text))

    return _set


def _data_lines(out):
    return [line for line in out.splitlines() if line]


def _words(out):
    return {line.split("\t")[0] for line in _data_lines(out)}


def test_main_default_reads_stdin_produces_output(stdin_with, capsys):
    stdin_with(SAMPLE_TEXT)

    main([])

    out = capsys.readouterr().out
    assert out != ""


def test_main_dash_reads_stdin_matches_default(stdin_with, capsys):
    stdin_with(SAMPLE_TEXT)
    main([])
    default_out = capsys.readouterr().out

    stdin_with(SAMPLE_TEXT)
    main(["-"])
    dash_out = capsys.readouterr().out

    assert dash_out == default_out


@pytest.mark.parametrize("top", [1, 2, 3], ids=["top-1", "top-2", "top-3"])
def test_main_top_option_limits_rows(stdin_with, capsys, top):
    stdin_with(SAMPLE_TEXT)

    main(["--top", str(top)])

    out = capsys.readouterr().out
    assert len(_data_lines(out)) == top


def test_main_min_len_option_excludes_short_words(stdin_with, capsys):
    stdin_with(SAMPLE_TEXT)

    main(["--min-len", "3"])

    out = capsys.readouterr().out
    assert _words(out).isdisjoint({"a", "an"})


def test_main_case_sensitive_option_keeps_case_variants_separate(stdin_with, capsys):
    stdin_with("The the")

    main(["--case-sensitive"])

    out = capsys.readouterr().out
    assert _words(out) == {"The", "the"}


def test_main_default_folds_case_variants_together(stdin_with, capsys):
    stdin_with("The the")

    main([])

    out = capsys.readouterr().out
    assert "The" not in _words(out)


def test_main_tsv_output_ends_with_final_newline(stdin_with, capsys):
    stdin_with(SAMPLE_TEXT)

    main([])

    out = capsys.readouterr().out
    assert out.endswith("\n")


def test_main_json_output_ends_with_final_newline(stdin_with, capsys):
    stdin_with(SAMPLE_TEXT)

    main(["--json"])

    out = capsys.readouterr().out
    assert out.endswith("\n")


def test_main_json_option_emits_parseable_json(stdin_with, capsys):
    stdin_with(SAMPLE_TEXT)

    main(["--json"])

    out = capsys.readouterr().out
    assert json.loads(out) is not None


def test_main_empty_tsv_input_prints_nothing(stdin_with, capsys):
    stdin_with("")

    main([])

    out = capsys.readouterr().out
    assert out == ""
