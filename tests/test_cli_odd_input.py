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

def test_an_empty_text_is_refused_before_a_model_is_asked(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr("cursus.cli.ollama", lambda *a: pytest.fail("a model was asked"))
    empty = tmp_path / "empty.txt"
    empty.write_text(" \n\n", encoding="utf-8")
    for command in ("read", "prompt"):
        assert main([command, str(empty)]) == 2
        assert "has no text in it" in capsys.readouterr().err
