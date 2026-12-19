"""A quick picture of the flow that GitHub and most Markdown viewers draw, for checking a reading before opening Visio."""
from __future__ import annotations

import re

from cursus.model import Process, Step, with_stubs

_OPEN_CLOSE = {
    "start": ("([", "])"),
    "end": ("([", "])"),
    "task": ("[", "]"),
    "decision": ("{", "}"),
    "parallel": ("{{", "}}"),
    "subprocess": ("[[", "]]"),
    "document": ("[/", "/]"),
}


def _id(raw: str) -> str:
    return "n_" + re.sub(r"\W", "_", raw)


def _label(text: str) -> str:
    return '"' + text.replace("#", "#35;").replace('"', "#quot;").replace("<", "#lt;").replace(">", "#gt;").replace("\n", " ") + '"'


def _names(keys: list[tuple[str, str]]) -> dict[tuple[str, str], str]:
    """A name of its own for every step and lane: "a-b" and "a b" would otherwise both become n_a_b, one box."""
    out: dict[tuple[str, str], str] = {}
    taken: set[str] = set()
    for key in dict.fromkeys(keys):
        name = _id(key[1])
        while name in taken:
            name += "_"
        taken.add(name)
        out[key] = name
    return out


def _node(s: Step, name: str) -> str:
    a, b = _OPEN_CLOSE[s.kind]
    return f"{name}{a}{_label(s.text)}{b}"


def to_mermaid(p: Process) -> str:
    p = with_stubs(p)
    names = _names([("step", s.id) for s in p.steps] + [("step", i) for f in p.flows for i in (f.from_id, f.to_id)] + [("lane", l.id) for l in p.lanes])
    lines = ["flowchart LR"]
    if p.lanes:
        for lane in p.lanes:
            lines.append(f"  subgraph {names['lane', lane.id]}[{_label(lane.name)}]")
            lines += [f"    {_node(s, names['step', s.id])}" for s in p.steps if s.lane == lane.id]
            lines.append("  end")
    else:
        lines += [f"  {_node(s, names['step', s.id])}" for s in p.steps]
    for f in p.flows:
        arrow = f"-- {_label(f.label)} -->" if f.label else "-->"
        lines.append(f"  {names['step', f.from_id]} {arrow} {names['step', f.to_id]}")
    assumed = [names['step', s.id] for s in p.steps if s.assumed]
    if assumed:
        lines.append("  classDef assumed stroke-dasharray: 5 5")
        lines.append(f"  class {','.join(assumed)} assumed")
    return "\n".join(lines) + "\n"
