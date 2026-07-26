"""Environment-only configuration; secrets are excluded from representations."""
from pathlib import Path
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config=SettingsConfigDict(env_file=".env", extra="ignore")
    etsy_keystring: SecretStr=Field(default=SecretStr(""))
    etsy_shared_secret: SecretStr=Field(default=SecretStr(""))
    etsy_access_token: SecretStr=Field(default=SecretStr(""))
    etsy_refresh_token: SecretStr=Field(default=SecretStr(""))
    etsy_shop_id: int|None=None
    etsy_shop_name: str="3UpLabs"
    google_sheets_spreadsheet_id: SecretStr=Field(default=SecretStr(""))
    google_service_account_json: SecretStr=Field(default=SecretStr(""))
    data_dir: Path=Path("data")
    log_level: str="INFO"
    buyer_hash_salt: SecretStr=Field(default=SecretStr(""))
    request_delay_seconds: float=0
    capture_private_raw: bool=False
    base_url: str="https://openapi.etsy.com/v3/application"
    @property
    def api_key(self)->str: return self.etsy_keystring.get_secret_value()
