"""
FastAPI Configuration using Pydantic Settings

Supports Azure Key Vault integration via feature flag.
When USE_AZURE_KEY_VAULT=true, sensitive secrets are loaded from Azure Key Vault.
Otherwise, all settings are loaded from environment variables (default behavior).
"""
from pydantic_settings import BaseSettings
from pydantic import field_validator
from functools import lru_cache
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables or Azure Key Vault"""
    
    # Azure Key Vault settings (must be loaded from env, used to bootstrap secrets service)
    use_azure_key_vault: bool = False
    azure_key_vault_url: str = ""
    
    # Database (non-sensitive loaded from env, sensitive loaded via secrets service)
    database_url: str = "mysql+aiomysql://user:password@localhost:3306/oauth_email_app"
    db_host: str = "localhost"
    db_port: int = 3306
    db_user: str = "oauth_user"
    db_password: str = "password"
    db_name: str = "oauth_email_app"
    
    # Encryption
    encryption_key: str = ""
    
    # Application
    secret_key: str = "super-secret-key"
    frontend_url: str = "http://localhost:5173"
    backend_url: str = "http://localhost:8000"
    
    # Google OAuth
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/auth/callback/google"
    
    # Microsoft OAuth
    microsoft_client_id: str = ""
    microsoft_client_secret: str = ""
    microsoft_redirect_uri: str = "http://localhost:8000/auth/callback/microsoft"
    microsoft_tenant_id: str = "common"
    
    # Zoho OAuth
    zoho_client_id: str = ""
    zoho_client_secret: str = ""
    zoho_redirect_uri: str = "http://localhost:8000/auth/callback/zoho"
    zoho_domain: str = "com"  # Options: com, in, eu, com.au, jp, uk, ca, sa
    
    # CORS
    allowed_origins: str = "http://localhost:5173,http://localhost:3000"
    
    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",")]
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


def _load_settings_with_secrets() -> Settings:
    """
    Load settings, optionally fetching sensitive values from Azure Key Vault.
    
    This function first loads basic settings from environment/pydantic,
    then if Key Vault is enabled, it overrides sensitive fields with values from Key Vault.
    """
    # First, load base settings from environment
    base_settings = Settings()
    
    # If Key Vault is not enabled, return base settings as-is
    if not base_settings.use_azure_key_vault:
        return base_settings
    
    # Key Vault is enabled - import and use secrets service
    from services.secrets_service import SecretsService
    
    secrets = SecretsService(
        use_key_vault=True,
        vault_url=base_settings.azure_key_vault_url
    )
    
    # Create new settings with sensitive values from Key Vault
    # Non-sensitive values keep their env/default values
    return Settings(
        # Key Vault settings (from env)
        use_azure_key_vault=base_settings.use_azure_key_vault,
        azure_key_vault_url=base_settings.azure_key_vault_url,
        
        # Database
        database_url=base_settings.database_url,
        db_host=base_settings.db_host,
        db_port=base_settings.db_port,
        db_user=secrets.get_secret("db-user", base_settings.db_user),
        db_password=secrets.get_secret("db-password", base_settings.db_password),
        db_name=base_settings.db_name,
        
        # Encryption (sensitive)
        encryption_key=secrets.get_secret("encryption-key", base_settings.encryption_key),
        
        # Application
        secret_key=secrets.get_secret("secret-key", base_settings.secret_key),
        frontend_url=base_settings.frontend_url,
        backend_url=base_settings.backend_url,
        
        # Google OAuth (sensitive)
        google_client_id=secrets.get_secret("google-client-id", base_settings.google_client_id),
        google_client_secret=secrets.get_secret("google-client-secret", base_settings.google_client_secret),
        google_redirect_uri=base_settings.google_redirect_uri,
        
        # Microsoft OAuth (sensitive)
        microsoft_client_id=secrets.get_secret("microsoft-client-id", base_settings.microsoft_client_id),
        microsoft_client_secret=secrets.get_secret("microsoft-client-secret", base_settings.microsoft_client_secret),
        microsoft_redirect_uri=base_settings.microsoft_redirect_uri,
        microsoft_tenant_id=base_settings.microsoft_tenant_id,
        
        # Zoho OAuth (sensitive)
        zoho_client_id=secrets.get_secret("zoho-client-id", base_settings.zoho_client_id),
        zoho_client_secret=secrets.get_secret("zoho-client-secret", base_settings.zoho_client_secret),
        zoho_redirect_uri=base_settings.zoho_redirect_uri,
        zoho_domain=base_settings.zoho_domain,
        
        # CORS
        allowed_origins=base_settings.allowed_origins,
    )


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return _load_settings_with_secrets()


def reset_settings_cache():
    """Clear the settings cache. Useful for testing."""
    get_settings.cache_clear()

