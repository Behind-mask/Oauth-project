"""
Secrets Service - Unified interface for retrieving secrets from Azure Key Vault or environment variables.

This service provides a feature-flag controlled abstraction for secrets management.
When USE_AZURE_KEY_VAULT is enabled, secrets are fetched from Azure Key Vault.
Otherwise, secrets are read from environment variables (current behavior).
"""
import os
import logging
from typing import Optional, Dict
from functools import lru_cache

logger = logging.getLogger(__name__)


class SecretsService:
    """
    Unified interface for retrieving secrets from Azure Key Vault or environment variables.
    
    Azure Key Vault secret names use hyphens (e.g., 'google-client-secret'),
    while environment variables use underscores (e.g., 'GOOGLE_CLIENT_SECRET').
    This service handles the translation automatically.
    """
    
    # Mapping of secret names (Key Vault format) to environment variable names
    SECRET_MAPPINGS = {
        "google-client-id": "GOOGLE_CLIENT_ID",
        "google-client-secret": "GOOGLE_CLIENT_SECRET",
        "microsoft-client-id": "MICROSOFT_CLIENT_ID",
        "microsoft-client-secret": "MICROSOFT_CLIENT_SECRET",
        "zoho-client-id": "ZOHO_CLIENT_ID",
        "zoho-client-secret": "ZOHO_CLIENT_SECRET",
        "db-password": "DB_PASSWORD",
        "db-user": "DB_USER",
        "secret-key": "SECRET_KEY",
        "encryption-key": "ENCRYPTION_KEY",
    }
    
    def __init__(self, use_key_vault: bool = False, vault_url: Optional[str] = None):
        """
        Initialize the secrets service.
        
        Args:
            use_key_vault: If True, fetch secrets from Azure Key Vault. If False, use environment variables.
            vault_url: The Azure Key Vault URL (required if use_key_vault is True).
        """
        self.use_key_vault = use_key_vault
        self.vault_url = vault_url
        self._client = None
        self._cache: Dict[str, str] = {}
        
        if use_key_vault:
            if not vault_url:
                raise ValueError("AZURE_KEY_VAULT_URL is required when USE_AZURE_KEY_VAULT is enabled")
            self._init_key_vault_client()
    
    def _init_key_vault_client(self):
        """Initialize the Azure Key Vault client with DefaultAzureCredential."""
        try:
            from azure.identity import DefaultAzureCredential
            from azure.keyvault.secrets import SecretClient
            
            credential = DefaultAzureCredential()
            self._client = SecretClient(vault_url=self.vault_url, credential=credential)
            logger.info(f"Azure Key Vault client initialized for: {self.vault_url}")
        except ImportError:
            raise ImportError(
                "Azure SDK packages are required for Key Vault integration. "
                "Install with: pip install azure-identity azure-keyvault-secrets"
            )
        except Exception as e:
            logger.error(f"Failed to initialize Azure Key Vault client: {e}")
            raise
    
    def get_secret(self, name: str, default: str = "") -> str:
        """
        Retrieve a secret by name.
        
        Args:
            name: The secret name in Key Vault format (hyphenated, e.g., 'google-client-secret')
                  OR environment variable format (underscored, e.g., 'GOOGLE_CLIENT_SECRET')
            default: Default value if secret is not found.
            
        Returns:
            The secret value, or the default if not found.
        """
        # Normalize the name to Key Vault format for cache key
        cache_key = name.lower().replace("_", "-")
        
        # Check cache first
        if cache_key in self._cache:
            return self._cache[cache_key]
        
        # Get the environment variable name
        env_var_name = self.SECRET_MAPPINGS.get(cache_key, name.upper().replace("-", "_"))
        
        if self.use_key_vault and self._client:
            try:
                secret = self._client.get_secret(cache_key)
                value = secret.value
                self._cache[cache_key] = value
                logger.debug(f"Retrieved secret '{cache_key}' from Azure Key Vault")
                return value
            except Exception as e:
                logger.warning(f"Failed to get secret '{cache_key}' from Key Vault: {e}. Falling back to env var.")
                # Fall through to environment variable
        
        # Read from environment variable
        value = os.environ.get(env_var_name, default)
        if value != default:
            self._cache[cache_key] = value
            logger.debug(f"Retrieved secret '{cache_key}' from environment variable '{env_var_name}'")
        return value
    
    def get_secret_by_env_name(self, env_var_name: str, default: str = "") -> str:
        """
        Retrieve a secret using the environment variable name format.
        
        This is a convenience method that accepts the environment variable name
        (e.g., 'GOOGLE_CLIENT_SECRET') and translates it to the Key Vault format internally.
        
        Args:
            env_var_name: The environment variable name (e.g., 'GOOGLE_CLIENT_SECRET')
            default: Default value if secret is not found.
            
        Returns:
            The secret value, or the default if not found.
        """
        # Convert env var name to Key Vault format
        key_vault_name = env_var_name.lower().replace("_", "-")
        return self.get_secret(key_vault_name, default)
    
    def clear_cache(self):
        """Clear the secrets cache. Useful for testing or forcing a refresh."""
        self._cache.clear()
        logger.debug("Secrets cache cleared")


# Singleton instance
_secrets_service: Optional[SecretsService] = None


def get_secrets_service() -> SecretsService:
    """
    Get the singleton secrets service instance.
    
    The service is initialized based on environment variables:
    - USE_AZURE_KEY_VAULT: Set to 'true' to enable Azure Key Vault
    - AZURE_KEY_VAULT_URL: The Key Vault URL (required if Key Vault is enabled)
    
    Returns:
        The configured SecretsService instance.
    """
    global _secrets_service
    if _secrets_service is None:
        use_key_vault = os.environ.get("USE_AZURE_KEY_VAULT", "false").lower() == "true"
        vault_url = os.environ.get("AZURE_KEY_VAULT_URL", "")
        
        _secrets_service = SecretsService(
            use_key_vault=use_key_vault,
            vault_url=vault_url if vault_url else None
        )
        
        if use_key_vault:
            logger.info("Secrets service initialized with Azure Key Vault")
        else:
            logger.info("Secrets service initialized with environment variables")
    
    return _secrets_service


def reset_secrets_service():
    """Reset the singleton instance. Useful for testing."""
    global _secrets_service
    _secrets_service = None
