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
