from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration settings"""
    
    # Tinybird Configuration
    tinybird_api_url: str
    tinybird_bearer_token: str
    
    # Gemini API Configuration
    gemini_api_key: str
    
    # Application Configuration
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Initialize settings
settings = Settings()
