"""
Unit tests for Secrets Service
"""
import pytest
import os
from unittest.mock import MagicMock, patch


class TestSecretsServiceLocal:
    """Tests for SecretsService in local mode (USE_AZURE_KEY_VAULT=false)"""
    
    @pytest.fixture(autouse=True)
    def reset_singleton(self):
        """Reset the singleton before each test"""
        import services.secrets_service as secrets_module
        secrets_module._secrets_service = None
        yield
        secrets_module._secrets_service = None
    
    def test_get_secret_from_env_var(self):
        """Test retrieving a secret from environment variable"""
        from services.secrets_service import SecretsService
        
        # Set up environment variable
        os.environ["GOOGLE_CLIENT_ID"] = "test-google-client-id"
        
        try:
            service = SecretsService(use_key_vault=False)
            result = service.get_secret("google-client-id")
            
            assert result == "test-google-client-id"
        finally:
            del os.environ["GOOGLE_CLIENT_ID"]
    
    def test_get_secret_returns_default_when_not_found(self):
        """Test that default value is returned when secret is not found"""
        from services.secrets_service import SecretsService
        
        # Ensure env var doesn't exist
        if "NONEXISTENT_SECRET" in os.environ:
            del os.environ["NONEXISTENT_SECRET"]
        
        service = SecretsService(use_key_vault=False)
        result = service.get_secret("nonexistent-secret", default="default-value")
        
        assert result == "default-value"
    
    def test_get_secret_by_env_name(self):
        """Test retrieving secret using environment variable name format"""
        from services.secrets_service import SecretsService
        
        os.environ["MICROSOFT_CLIENT_SECRET"] = "test-ms-secret"
        
        try:
            service = SecretsService(use_key_vault=False)
            result = service.get_secret_by_env_name("MICROSOFT_CLIENT_SECRET")
            
            assert result == "test-ms-secret"
        finally:
            del os.environ["MICROSOFT_CLIENT_SECRET"]
    
    def test_secret_caching(self):
        """Test that secrets are cached after first retrieval"""
        from services.secrets_service import SecretsService
        
        os.environ["SECRET_KEY"] = "cached-secret"
        
        try:
            service = SecretsService(use_key_vault=False)
            
            # First call
            result1 = service.get_secret("secret-key")
            
            # Change the env var (should not affect cached value)
            os.environ["SECRET_KEY"] = "new-value"
            
            # Second call should return cached value
            result2 = service.get_secret("secret-key")
            
            assert result1 == "cached-secret"
            assert result2 == "cached-secret"
        finally:
            del os.environ["SECRET_KEY"]
    
    def test_clear_cache(self):
        """Test that clearing cache allows fresh retrieval"""
        from services.secrets_service import SecretsService
        
        os.environ["ENCRYPTION_KEY"] = "original-key"
        
        try:
            service = SecretsService(use_key_vault=False)
            
            # First call
            result1 = service.get_secret("encryption-key")
            
            # Change the env var
            os.environ["ENCRYPTION_KEY"] = "new-key"
            
            # Clear cache
            service.clear_cache()
            
            # Should get new value
            result2 = service.get_secret("encryption-key")
            
            assert result1 == "original-key"
            assert result2 == "new-key"
        finally:
            del os.environ["ENCRYPTION_KEY"]


class TestSecretsServiceKeyVault:
    """Tests for SecretsService in Azure Key Vault mode"""
    
    @pytest.fixture(autouse=True)
    def reset_singleton(self):
        """Reset the singleton before each test"""
        import services.secrets_service as secrets_module
        secrets_module._secrets_service = None
        yield
        secrets_module._secrets_service = None
    
    def test_key_vault_requires_url(self):
        """Test that Key Vault mode requires a vault URL"""
        from services.secrets_service import SecretsService
        
        with pytest.raises(ValueError, match="AZURE_KEY_VAULT_URL is required"):
            SecretsService(use_key_vault=True, vault_url=None)
    
    @patch('azure.keyvault.secrets.SecretClient')
    @patch('azure.identity.DefaultAzureCredential')
    def test_get_secret_from_key_vault(self, mock_credential, mock_client_class):
        """Test retrieving a secret from Azure Key Vault"""
        from services.secrets_service import SecretsService
        
        # Mock the SecretClient
        mock_secret = MagicMock()
        mock_secret.value = "key-vault-secret-value"
        mock_client = MagicMock()
        mock_client.get_secret.return_value = mock_secret
        mock_client_class.return_value = mock_client
        
        service = SecretsService(
            use_key_vault=True,
            vault_url="https://my-vault.vault.azure.net/"
        )
        
        result = service.get_secret("google-client-secret")
        
        assert result == "key-vault-secret-value"
        mock_client.get_secret.assert_called_once_with("google-client-secret")
    
    @patch('azure.keyvault.secrets.SecretClient')
    @patch('azure.identity.DefaultAzureCredential')
    def test_fallback_to_env_on_key_vault_error(self, mock_credential, mock_client_class):
        """Test fallback to environment variable when Key Vault fails"""
        from services.secrets_service import SecretsService
        
        # Mock the SecretClient to raise an exception
        mock_client = MagicMock()
        mock_client.get_secret.side_effect = Exception("Key Vault error")
        mock_client_class.return_value = mock_client
        
        # Set up fallback environment variable
        os.environ["ZOHO_CLIENT_ID"] = "fallback-zoho-id"
        
        try:
            service = SecretsService(
                use_key_vault=True,
                vault_url="https://my-vault.vault.azure.net/"
            )
            
            result = service.get_secret("zoho-client-id")
            
            assert result == "fallback-zoho-id"
        finally:
            del os.environ["ZOHO_CLIENT_ID"]


class TestGetSecretsServiceSingleton:
    """Tests for the get_secrets_service singleton function"""
    
    @pytest.fixture(autouse=True)
    def reset_singleton(self):
        """Reset the singleton before each test"""
        import services.secrets_service as secrets_module
        secrets_module._secrets_service = None
        yield
        secrets_module._secrets_service = None
    
    def test_returns_local_service_by_default(self):
        """Test that singleton returns local service when Key Vault is disabled"""
        # Ensure Key Vault is disabled
        os.environ["USE_AZURE_KEY_VAULT"] = "false"
        
        try:
            from services.secrets_service import get_secrets_service
            
            service = get_secrets_service()
            
            assert service is not None
            assert service.use_key_vault is False
        finally:
            del os.environ["USE_AZURE_KEY_VAULT"]
    
    def test_singleton_returns_same_instance(self):
        """Test that singleton returns the same instance on subsequent calls"""
        os.environ["USE_AZURE_KEY_VAULT"] = "false"
        
        try:
            from services.secrets_service import get_secrets_service
            
            service1 = get_secrets_service()
            service2 = get_secrets_service()
            
            assert service1 is service2
        finally:
            del os.environ["USE_AZURE_KEY_VAULT"]
    
    def test_reset_secrets_service(self):
        """Test that reset_secrets_service creates a new instance"""
        os.environ["USE_AZURE_KEY_VAULT"] = "false"
        
        try:
            from services.secrets_service import get_secrets_service, reset_secrets_service
            
            service1 = get_secrets_service()
            reset_secrets_service()
            service2 = get_secrets_service()
            
            assert service1 is not service2
        finally:
            del os.environ["USE_AZURE_KEY_VAULT"]
