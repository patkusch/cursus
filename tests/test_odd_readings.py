"""Readings and text with awkward characters, names that clash, and files that cannot be used."""
import io
import json
from pathlib import Path

import pytest
from openpyxl import load_workbook

from cursus.answers import parse_answers
from cursus.check import quote_found
from cursus.cli import main
from cursus.datavis import rows, write_xlsx
from cursus.mermaid import to_mermaid
from cursus.model import Process
from cursus.read import ReadError, ollama
from cursus.visio import verify, write_vsdx

EX = Path(__file__).resolve().parent.parent / "examples" / "expense-claim"
READING = EX / "reading.json"
SOURCE = EX / "process.txt"


def process(middle="Check the claim", title="Claims", ids=("in", "work", "out"), lane=None):
    a, b, c = ids
    return Process.model_validate({
        "title": title,
        "lanes": [{"id": lane, "name": "Finance"}] if lane else [],
        "steps": [
            {"id": a, "kind": "start", "text": "Start", "lane": lane},
            {"id": b, "kind": "task", "text": middle, "quote": "check the claim", "lane": lane},
            {"id": c, "kind": "end", "text": "End", "lane": lane},
        ],
        "flows": [{"from": a, "to": b}, {"from": b, "to": c}],
    })


def test_a_quote_must_be_whole_words():
    assert not quote_found("approved", "The claim is unapproved.")
    assert not quote_found("pay the claim", "They repay the claimant.")
    assert quote_found("approved", "The claim is approved.")
    assert quote_found("£50 or more", "Claims of £50 or more go to finance.")


def test_names_that_look_alike_stay_separate_boxes_in_the_picture():
    picture = to_mermaid(process(ids=("a-b", "a b", "a_b")))
    boxes = [line.split("[")[0].split("(")[0].strip() for line in picture.splitlines() if '"' in line]
    assert len(set(boxes)) == 3
    picture = to_mermaid(process(ids=("in", "finance", "out"), lane="finance"))
    assert "subgraph n_finance[" not in picture  # the box of that name is inside this lane


def test_signs_in_a_label_are_shown_as_written_in_the_picture():
    picture = to_mermaid(process("Is it <50 or #1; or >90?"))
    assert "Is it #lt;50 or #35;1; or #gt;90?" in picture


def test_a_label_that_starts_with_an_equals_sign_is_text_not_a_formula(tmp_path):
    sheet = load_workbook(write_xlsx(process("=SUM(A1) is checked"), tmp_path / "t.xlsx")).active
    cell = sheet["B3"]
    assert (cell.value, cell.data_type) == ("=SUM(A1) is checked", "s")


def test_a_comma_in_a_step_name_does_not_add_an_arrow():
    table = rows(process(ids=("in", "a,b", "out")))
    assert table[0][2] == table[1][0] == "a;b"


def test_hidden_control_characters_do_not_spoil_the_files(tmp_path):
    p = process("Check\x0bthe \x02claim", title="Claims\x0c")
    assert verify(write_vsdx(p, tmp_path / "t.vsdx")) == []
    assert load_workbook(write_xlsx(p, tmp_path / "t.xlsx")).active["B3"].value == "Check the  claim"


def test_a_backslash_in_the_title_is_kept(tmp_path):
    path = write_vsdx(process(title=r"Claims \Branch \1"), tmp_path / "t.vsdx")
    assert verify(path) == []
    import zipfile

    with zipfile.ZipFile(path) as z:
        assert r"<dc:title>Claims \Branch \1</dc:title>" in z.read("docProps/core.xml").decode("utf-8")


def test_a_seed_that_is_not_a_drawing_gets_a_plain_message(tmp_path, capsys):
    junk = tmp_path / "mine.vsdx"
    junk.write_text("not a drawing")
    assert main(["build", str(READING), "--out", str(tmp_path / "out"), "--seed", str(junk)]) == 2
    assert "mine.vsdx is not a Visio drawing (.vsdx)" in capsys.readouterr().err


def test_an_answer_with_a_heading_in_it_is_kept_whole():
    page = "## 1. What if?\n\nAnswer: Ask first.\n\n## Exceptions\nNone on Fridays.\n\n## 2. And then?\n\nAnswer: Stop."
    assert parse_answers(page) == [("What if?", "Ask first. ## Exceptions None on Fridays."), ("And then?", "Stop.")]


def test_a_reading_that_cannot_be_saved_is_refused_before_the_model_runs(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr("cursus.cli.ollama", lambda *a: pytest.fail("a model was asked"))
    assert main(["read", str(SOURCE), "-o", str(tmp_path)]) == 2
    assert "is a folder" in capsys.readouterr().err


def test_prompt_and_questions_make_the_folder_they_write_to(tmp_path):
    for command, given in (("prompt", SOURCE), ("questions", READING)):
        target = tmp_path / command / "new" / "page.txt"
        assert main([command, str(given), "-o", str(target)]) == 0
        assert target.stat().st_size > 0


def test_a_case_that_does_not_exist_is_refused(tmp_path, capsys):
    (tmp_path / "cases").mkdir()
    assert main(["score", "--bench", str(tmp_path), "--model", "m", "--only", "nosuch"]) == 2
    assert "no case called nosuch" in capsys.readouterr().err
    assert not (tmp_path / "SCOREBOARD.md").exists()


def test_an_answer_that_is_not_from_ollama_gets_a_plain_message(monkeypatch):
    for reply in (b"<html>hello</html>", b"{}", json.dumps({"message": None}).encode()):
        monkeypatch.setattr("urllib.request.urlopen", lambda *a, reply=reply, **k: io.BytesIO(reply))
        with pytest.raises(ReadError, match="did not answer the way Ollama does"):
            ollama("m")([{"role": "user", "content": "hi"}])
