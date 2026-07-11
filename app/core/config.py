from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Configurações centrais da aplicação.
    Cada atributo aqui é lido automaticamente do arquivo .env
    (ou das variáveis de ambiente reais, em produção).
    """

    # Banco de dados
    database_url: str = "postgresql+asyncpg://jobtracker:jobtracker@localhost:5432/jobtracker"

    # JWT
    secret_key: str = "change-this-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 1 dia

    # App
    app_name: str = "Job Tracker API"
    debug: bool = True

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


# Instância única, importada em todo o projeto.
settings = Settings()