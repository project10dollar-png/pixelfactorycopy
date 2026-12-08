from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_name: str = "Pixel Factory"
    environment: str = "development"
    pixel_factory_api_key: str = "change-me"
    max_batch_images: int = 100
    default_width: int = 1024
    default_height: int = 1024
    comfyui_base_url: str = ""
    comfyui_workflow_path: str = "workflows/text_to_image_api.json"
    comfyui_poll_seconds: float = 2.0
    comfyui_timeout_seconds: int = 900
    output_dir: str = "storage"
    r2_account_id: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_bucket: str = ""
    r2_endpoint_url: str = ""
    r2_public_base_url: str = ""

    @property
    def r2_enabled(self) -> bool:
        return bool(self.r2_access_key_id and self.r2_secret_access_key and self.r2_bucket and self.r2_endpoint_url)

@lru_cache
def get_settings() -> Settings:
    return Settings()
