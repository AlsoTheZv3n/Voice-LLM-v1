"""Zentrale Konfiguration via pydantic-settings.

Phase 0.5 - alle Umgebungsvariablen werden aus .env geladen.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Pflicht via .env (siehe .env.example). Kein Default mit hardcoded Credentials.
    database_url: str

    device: str = "cuda"

    whisper_model_size: str = "base"
    whisper_language: str = "de"

    qwen_model_path: str = "Qwen/Qwen2.5-7B-Instruct"

    piper_model_path: str = "tts/voices/de_DE-thorsten-high.onnx"

    shell_whitelist_enabled: bool = True


settings = Settings()  # type: ignore[call-arg]  # pflicht-felder kommen aus .env
