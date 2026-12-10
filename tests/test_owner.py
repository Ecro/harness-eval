"""The reader quiz's grader sees each agent message whole."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from harness_eval import owner
from harness_eval.agent import Options


def test_the_grader_sees_the_whole_of_a_long_agent_message(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A cut at 1,500 characters once hid the end of long summaries from the grader, which then
    # marked true answers drawn from that end as unsupported.
    prompts: list[str] = []

    def fake(text: str, schema: dict[str, Any], *_: Any) -> tuple[dict[str, Any], float]:
        prompts.append(text)
        if "answers" in schema["properties"]:
            return {"answers": ["a"]}, 0.0
        return {"correct": [True], "reasons": ["r"]}, 0.0

    monkeypatch.setattr(owner, "schema_call", fake)
    tail = "NOT VERIFIED: the colour in a real terminal"
    message = "x" * 3000 + tail
    got = owner.quiz(
        ["What is unverified?"],
        message,
        [{"message": message, "sim": {"reply": "ok"}}],
        "",
        Options(out=tmp_path),
        tmp_path / "q",
        tmp_path,
    )
    assert got["score"] == 1.0
    assert got["reasons"] == ["r"]  # kept, so a reader can check how each answer was judged
    assert tail in prompts[1]
