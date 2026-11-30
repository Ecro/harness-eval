"""An API error in any CLI call stops the run, so a refused call is never scored as behaviour."""

from __future__ import annotations

import json

from harness_eval import agent


def test_usage_limit_stops_the_run() -> None:
    agent.STOP.clear()
    line = {
        "type": "result",
        "is_error": True,
        "terminal_reason": "api_error",
        "api_error": "usage_limit_reached",
        "result": "You've hit your 5-hour limit",
    }
    try:
        assert agent.cli_result(json.dumps(line))["is_error"]
        assert agent.STOP.is_set()
    finally:
        agent.STOP.clear()


def test_ordinary_result_does_not_stop() -> None:
    agent.STOP.clear()
    agent.cli_result(json.dumps({"type": "result", "is_error": False, "result": "ok"}))
    assert not agent.STOP.is_set()
