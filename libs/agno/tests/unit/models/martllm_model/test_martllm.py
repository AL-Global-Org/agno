"""Unit tests for the MartLLM model class.

MartLLM is an OpenAI-compatible marketplace, so the class is a thin OpenAILike
subclass. These tests pin the defaults and the missing-key behavior without any
network access. (The to_dict/from_dict round-trip is covered generically by
``test_provider_resolution.py`` via the provider registry.)
"""

import pytest

from agno.exceptions import ModelAuthenticationError
from agno.models.martllm import MartLLM
from agno.models.openai.like import OpenAILike


def test_defaults():
    """Defaults match the MartLLM OpenAI-compatible endpoint."""
    model = MartLLM(api_key="test-key")
    assert isinstance(model, OpenAILike)
    assert model.id == "deepseek/deepseek-v4.1-flash"
    assert model.name == "MartLLM"
    assert model.provider == "MartLLM"
    assert model.base_url == "https://api.martllm.com/v1"


def test_api_key_from_env(monkeypatch):
    """The API key is read from MARTLLM_API_KEY when not passed explicitly."""
    monkeypatch.setenv("MARTLLM_API_KEY", "env-key")
    assert MartLLM().api_key == "env-key"


def test_client_params_include_base_url():
    """Client params carry the configured key and base URL through to the SDK."""
    params = MartLLM(api_key="test-key")._get_client_params()
    assert params["api_key"] == "test-key"
    assert params["base_url"] == "https://api.martllm.com/v1"


def test_missing_api_key_raises(monkeypatch):
    """A missing API key raises ModelAuthenticationError rather than a client error."""
    monkeypatch.delenv("MARTLLM_API_KEY", raising=False)
    with pytest.raises(ModelAuthenticationError):
        MartLLM(api_key=None)._get_client_params()
