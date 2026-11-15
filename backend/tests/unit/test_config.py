from app.core.config import Settings

def test_settings_loads_from_env(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "x" * 32)
    monkeypatch.setenv("APP_ENV", "test")
    s = Settings()
    assert s.app_env == "test"
    assert s.secret_key.startswith("xxx")

def test_cors_origin_list_parses_comma_string(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "x" * 32)
    monkeypatch.setenv("CORS_ORIGINS", "http://a.com, http://b.com")
    s = Settings()
    assert s.cors_origin_list == ["http://a.com", "http://b.com"]