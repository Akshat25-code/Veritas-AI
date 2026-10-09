import pytest
from utils.llm_gateway import (
    mask_key,
    validate_key_and_capabilities,
    UniversalLLMGateway,
    ALLOWED_FRONTIER_MODELS,
    DISALLOWED_OBSOLETE_MODELS
)

def test_mask_key():
    assert mask_key("") == "Not Set"
    assert mask_key("AIzaSy1234567890abcdef1234567890X") == "AIzaSy1...7890X"
    assert mask_key("sk-proj-1234567890abcdefghijklmnop") == "sk-proj...lmnop"

def test_gatekeeper_blocks_obsolete_models():
    # Attempting to use GPT-3.5
    valid, msg, info = validate_key_and_capabilities(
        provider="openai",
        api_key="sk-test-12345678901234567890",
        requested_model="gpt-3.5-turbo"
    )
    assert not valid
    assert "generation too low" in msg.lower()
    assert info.get("disallowed") is True

    # Attempting to use Claude 2
    valid, msg, info = validate_key_and_capabilities(
        provider="anthropic",
        api_key="sk-ant-test12345678901234567890",
        requested_model="claude-2.0"
    )
    assert not valid
    assert "generation too low" in msg.lower()

    # Attempting to use Gemini 1.0
    valid, msg, info = validate_key_and_capabilities(
        provider="google",
        api_key="AIzaSy1234567890abcdef1234567890123",
        requested_model="gemini-1.0-pro"
    )
    assert not valid
    assert "generation too low" in msg.lower()

def test_gatekeeper_allows_frontier_models():
    # GPT-4o
    valid, msg, info = validate_key_and_capabilities(
        provider="openai",
        api_key="sk-test-12345678901234567890",
        requested_model="gpt-4o"
    )
    assert valid
    assert "verified" in msg.lower() or "active" in msg.lower()

    # Claude 3.5 Sonnet
    valid, msg, info = validate_key_and_capabilities(
        provider="anthropic",
        api_key="sk-ant-test12345678901234567890",
        requested_model="claude-3-5-sonnet-20241022"
    )
    assert valid

    # Gemini 2.5 Flash
    valid, msg, info = validate_key_and_capabilities(
        provider="google",
        api_key="AIzaSy1234567890abcdef1234567890123",
        requested_model="gemini-2.5-flash"
    )
    assert valid

def test_llm_gateway_offline_fallback():
    gw = UniversalLLMGateway(provider="openai", api_key="mock_offline_key", model="gpt-4o")
    res = gw.generate("Test verification prompt", json_mode=True)
    assert "verdict" in res
    assert "85.0" in res

def test_llm_gateway_disallows_generation_on_weak_model():
    gw = UniversalLLMGateway(provider="openai", api_key="sk-test", model="gpt-3.5-turbo")
    with pytest.raises(ValueError) as excinfo:
        gw.generate("Test prompt")
    assert "frontier reasoning models" in str(excinfo.value)
