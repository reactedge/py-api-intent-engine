from unittest.mock import patch

from app.config import BASE_DIR, Settings, settings
from app.model.RecommendationHandler import RecommendationHandler
from app.schemas import IntentRequest
from app.services.interpret import interpret_intent


def test_example_env_loads_local_resources(monkeypatch):
    for name in (
        "ALLOWED_ORIGINS", "FRONTEND_URL", "INTENT_PROMPT_URL",
        "ATTRIBUTE_SETTING_URL", "OPENAI_API_KEY", "CDN_FOLDER",
    ):
        monkeypatch.delenv(name, raising=False)
    config = Settings(_env_file=BASE_DIR / ".env.example")
    assert "http://localhost:5173" in config.allowed_origins()
    assert not config.openai_api_key
    prefix = f"http://127.0.0.1:8000/{config.cdn_folder}/"
    for url in (config.intent_prompt_url, config.attribute_setting_url):
        assert url.startswith(prefix)
        assert (BASE_DIR / "cdn" / url.removeprefix(prefix)).is_file()


def test_origins_from_file_and_process(tmp_path, monkeypatch):
    dotenv = tmp_path / ".env"
    dotenv.write_text("ALLOWED_ORIGINS=https://a.test, https://b.test\n")
    monkeypatch.delenv("FRONTEND_URL", raising=False)
    monkeypatch.delenv("ALLOWED_ORIGINS", raising=False)
    assert Settings(_env_file=dotenv).allowed_origins() == ["https://a.test", "https://b.test"]
    monkeypatch.setenv("ALLOWED_ORIGINS", "https://override.test")
    assert Settings(_env_file=dotenv).allowed_origins() == ["https://override.test"]


def test_blank_key_preserves_local_filtering_and_skips_openai(monkeypatch):
    monkeypatch.setattr(settings, "openai_api_key", "")
    request = IntentRequest.model_validate({
        "intent": {"text": "blue jacket"},
        "attributes": [{"code": "color", "options": [{"label": "Blue", "value": "57"}]}],
    })
    with (
        patch("app.services.interpret.load_attribute_setting", return_value=None),
        patch("app.services.interpret.call_model_with_cache") as model,
        patch("app.model.RecommendationHandler.OpenAI") as client,
    ):
        result = interpret_intent(request, prompt_override={"instructions": ["test"]})
        assert result["filters"][0]["value"] == "57"
        handler = RecommendationHandler("test", 0.2)
        assert handler.get_suggestions({}, "test", "default") == {"suggestions": []}
        model.assert_not_called()
        client.assert_not_called()
