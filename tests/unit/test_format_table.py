# AC#2: format_table formats rows as word\tcount separated by \n and returns '' for empty input
# (rationale from subtask format-table-rows-and-empty, target wordfreq/cli.py::format_table)

from wordfreq.cli import format_table


def test_format_table_two_rows_joined_with_newline_and_tab_separated():
    rows = [("the", 3), ("cat", 1)]

    result = format_table(rows)

    assert result == "the\t3\ncat\t1"


def test_format_table_output_has_no_trailing_newline():
    rows = [("the", 3), ("cat", 1)]

    result = format_table(rows)

    assert not result.endswith("\n")


def test_format_table_empty_input_returns_empty_string():
    result = format_table([])

    assert result == ""
