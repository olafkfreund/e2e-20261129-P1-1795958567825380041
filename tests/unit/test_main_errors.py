# Criterion (AC#3): main returns 2 with non-empty stderr on invalid args or
# missing files; --top 0 succeeds (returns 0, no rows).
import pytest

from wordfreq.cli import main


@pytest.fixture
def sample_file(tmp_path):
    path = tmp_path / "sample.txt"
    path.write_text("alpha alpha beta\n", encoding="utf-8")
    return path


@pytest.mark.parametrize(
    "extra_args",
    [
        pytest.param(["--top", "-1"], id="negative-top"),
        pytest.param(["--min-len", "0"], id="min-len-zero"),
        pytest.param(["--top", "abc"], id="non-integer-top"),
        pytest.param(["--min-len", "1.5"], id="non-integer-min-len"),
    ],
)
def test_main_invalid_args_returns_two(sample_file, capsys, extra_args):
    exit_code = main([*extra_args, str(sample_file)])
    assert exit_code == 2


@pytest.mark.parametrize(
    "extra_args",
    [
        pytest.param(["--top", "-1"], id="negative-top"),
        pytest.param(["--min-len", "0"], id="min-len-zero"),
        pytest.param(["--top", "abc"], id="non-integer-top"),
        pytest.param(["--min-len", "1.5"], id="non-integer-min-len"),
    ],
)
def test_main_invalid_args_writes_stderr(sample_file, capsys, extra_args):
    main([*extra_args, str(sample_file)])
    captured = capsys.readouterr()
    assert captured.err.strip() != ""


def test_main_missing_file_returns_two(tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    exit_code = main([str(missing)])
    assert exit_code == 2


def test_main_missing_file_writes_stderr(tmp_path, capsys):
    missing = tmp_path / "does_not_exist.txt"
    main([str(missing)])
    captured = capsys.readouterr()
    assert captured.err.strip() != ""


def test_main_top_zero_returns_zero(sample_file):
    exit_code = main(["--top", "0", str(sample_file)])
    assert exit_code == 0


def test_main_top_zero_prints_no_rows(sample_file, capsys):
    main(["--top", "0", str(sample_file)])
    captured = capsys.readouterr()
    assert "alpha" not in captured.out and "beta" not in captured.out
