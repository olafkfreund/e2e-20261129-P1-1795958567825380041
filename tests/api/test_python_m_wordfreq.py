# AC#3: main and python -m wordfreq read from sys.stdin by default and return 0 or 2.
# Subtask: Verify `python -m wordfreq` run as a subprocess reads stdin, emits
# JSON/TSV with a trailing newline, and exits 2 with stderr for a missing file.
import subprocess
import sys

import pytest


@pytest.fixture
def run_wordfreq():
    def _run(args=None, stdin_text=""):
        cmd = [sys.executable, "-m", "wordfreq"] + (args or [])
        return subprocess.run(
            cmd,
            input=stdin_text,
            capture_output=True,
            text=True,
            timeout=30,
        )

    return _run


def test_python_m_wordfreq_stdin_input_exit_code_zero(run_wordfreq):
    result = run_wordfreq(stdin_text="the cat and the dog\n")
    assert result.returncode == 0


def test_python_m_wordfreq_stdin_output_ends_with_trailing_newline(run_wordfreq):
    result = run_wordfreq(stdin_text="the cat and the dog\n")
    assert result.stdout.endswith("\n")


def test_python_m_wordfreq_missing_file_exit_code_two(run_wordfreq, tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    result = run_wordfreq(args=[str(missing)])
    assert result.returncode == 2


def test_python_m_wordfreq_missing_file_writes_stderr(run_wordfreq, tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    result = run_wordfreq(args=[str(missing)])
    assert result.stderr.strip() != ""
