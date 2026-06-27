from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Stera Episode Studio"
    app_env: str = "development"
    api_prefix: str = "/api"

    recordings_dir: str = "../recordings"
    episodes_dir: str = "../episodes"
    reports_dir: str = "../reports"
    database_url: str = "sqlite:///../data/app.db"
    processing_backend: str = "auto"
    stera_face_blur_model: str = "mediapipe"
    stera_export_mode: str = "preview"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    @property
    def backend_dir(self) -> Path:
        return Path(__file__).resolve().parents[2]

    def resolve_path(self, path_value: str) -> Path:
        path = Path(path_value)
        if path.is_absolute():
            return path
        return (self.backend_dir / path).resolve()


settings = Settings()
