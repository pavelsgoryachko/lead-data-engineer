"""Shared fixtures: a scripted fake Claude client so tests never call the API."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from anthropic.types.beta import BetaMessage

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_data"


def make_message(stop_reason: str, content: list[dict[str, Any]]) -> BetaMessage:
    return BetaMessage.model_validate(
        {
            "id": "msg_test",
            "type": "message",
            "role": "assistant",
            "model": "claude-opus-5-5",
            "stop_reason": stop_reason,
            "stop_sequence": None,
            "content": content,
            "usage": {"input_tokens": 10, "output_tokens": 10},
        }
    )


class FakeClient:
    """Mimics ``client.beta.messages.create`` with pre-scripted responses."""

    def __init__(self, responses: list[BetaMessage]) -> None:
        self._responses = list(responses)
        self.calls: list[dict[str, Any]] = []
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self._create))

    def _create(self, **kwargs: Any) -> BetaMessage:
        # Snapshot the messages list: the agent keeps appending to it.
        self.calls.append({**kwargs, "messages": list(kwargs["messages"])})
        return self._responses.pop(0)


@pytest.fixture
def data_dir() -> Path:
    return SAMPLE_DIR
