"""Files that cannot be read, options that make no sense, and text that is not there."""
from pathlib import Path

import pytest

from cursus.cli import main

EX = Path(__file__).resolve().parent.parent / "examples" / "expense-claim"
READING = EX / "reading.json"
SOURCE = EX / "process.txt"
ANSWERS = EX / "answers.md"

def test_a_number_of_tries_that_makes_no_sense_is_refused(capsys):
    for args in (["read", str(SOURCE), "--repairs", "-1"], ["score", "--runs", "0"], ["score", "--repairs", "-2"]):
        with pytest.raises(SystemExit) as e:
            main(args)
        assert e.value.code == 2
        assert "or more" in capsys.readouterr().err

def test_answers_without_the_source_are_refused(tmp_path, capsys):
    for args in (["check", str(READING)], ["build", str(READING), "--out", str(tmp_path)]):
        assert main([*args, "--answers", str(ANSWERS)]) == 2
        assert "--answers needs --source" in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == []
