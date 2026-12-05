from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aeef.dataset import read_fixture
from aeef.diagnostics import baseline
from aeef.providers import OpenAIProvider, ProviderFailure


def test_structured_adapter_and_cost(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-not-a-real-key")
    observation = read_fixture(Path("fixtures/development"), "boot.json").observation
    provider = OpenAIProvider("test-model", 1, 2)
    provider.client = Mock()
    provider.client.responses.parse.return_value = SimpleNamespace(
        output_parsed=baseline(observation).diagnosis,
        usage=SimpleNamespace(input_tokens=100, output_tokens=50),
    )
    output = provider.diagnose(observation)
    assert output.usage.estimated_cost_usd == pytest.approx(0.0002)
    request = provider.client.responses.parse.call_args.kwargs
    assert "expected" not in request["input"]
    assert request["store"] is False
    provider.client.responses.parse.return_value.output_parsed = None
    with pytest.raises(ProviderFailure):
        provider.diagnose(observation)


def test_missing_provider_usage_is_explicit(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-not-a-real-key")
    observation = read_fixture(Path("fixtures/development"), "boot.json").observation
    provider = OpenAIProvider("test-model")
    provider.client = Mock()
    provider.client.responses.parse.return_value = SimpleNamespace(
        output_parsed=baseline(observation).diagnosis, usage=None
    )
    assert provider.diagnose(observation).usage.available is False
