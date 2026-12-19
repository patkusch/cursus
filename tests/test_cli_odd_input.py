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

def test_a_word_document_or_a_folder_gets_a_plain_message(tmp_path, capsys):
    word = tmp_path / "process.docx"
    word.write_bytes(b"PK\x03\x04\xff\xfe\x80 not text")
    assert main(["prompt", str(word)]) == 2
    assert "not a plain text file" in capsys.readouterr().err
    assert main(["check", str(word)]) == 2
    assert "not a plain text file" in capsys.readouterr().err
    assert main(["prompt", str(tmp_path)]) == 2
    assert capsys.readouterr().err.startswith("error: ")

def test_an_ollama_address_can_be_written_the_short_way():
    from cursus.read import ollama_url

    for given, want in (
        ("localhost:11434", "http://localhost:11434"), ("mybox", "http://mybox:11434"), ("0.0.0.0", "http://localhost:11434"),
        ("http://localhost:11434/", "http://localhost:11434"), ("https://models.example", "https://models.example"),
    ):
        assert ollama_url(given) == want


def test_a_short_address_nobody_answers_on_is_a_plain_message(capsys):
    assert main(["read", str(SOURCE), "--host", "127.0.0.1:1"]) == 2
    assert "could not reach Ollama at http://127.0.0.1:1" in capsys.readouterr().err
