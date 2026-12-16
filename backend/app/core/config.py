from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "DARS LAB API"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://darslab:darslab@localhost:5432/darslab"
    jwt_secret: str = "development-only-change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    cors_origins: str = "http://localhost:3000"

    email_provider: str = "resend"
    resend_api_key: str = ""
    resend_from_email: str = ""
    resend_api_url: str = "https://api.resend.com/emails"

    sms_provider: str = "playmobile"
    super_admin_emails: str = ""
    playmobile_username: str = ""
    playmobile_password: str = ""
    playmobile_originator: str = ""
    playmobile_api_url: str = "https://send.smsxabar.uz/broker-api/send"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
