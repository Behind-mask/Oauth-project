"""
Unit tests for OAuth service
"""
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime, timedelta
import base64
import hashlib


class TestOAuthService:
    """Tests for OAuth service functionality"""
    
    @pytest.fixture
    def mock_settings(self):
        """Mock settings"""
        with patch('services.oauth_service.get_settings') as mock:
            settings = MagicMock()
            settings.google_client_id = "test-google-client-id"
            settings.google_client_secret = "test-google-client-secret"
            settings.google_redirect_uri = "http://localhost:8000/auth/callback/google"
            settings.microsoft_client_id = "test-microsoft-client-id"
            settings.microsoft_client_secret = "test-microsoft-client-secret"
            settings.microsoft_redirect_uri = "http://localhost:8000/auth/callback/microsoft"
            settings.microsoft_tenant_id = "common"
            settings.zoho_client_id = "test-zoho-client-id"
            settings.zoho_client_secret = "test-zoho-client-secret"
            settings.zoho_redirect_uri = "http://localhost:8000/auth/callback/zoho"
            settings.secret_key = "test-secret-key"
            settings.encryption_key = base64.urlsafe_b64encode(
                hashlib.sha256(b"test-secret-key").digest()
            ).decode()
            mock.return_value = settings
            yield settings
    
    def test_get_google_authorization_url(self, mock_settings):
        """Test Google authorization URL generation"""
        from services.oauth_service import OAuthService
        
        oauth_service = OAuthService(db=None)
        url = oauth_service.get_authorization_url("google")
        
        assert "accounts.google.com" in url
        assert "client_id=test-google-client-id" in url
        assert "response_type=code" in url
        assert "gmail" in url.lower()
    
    def test_get_microsoft_authorization_url(self, mock_settings):
        """Test Microsoft authorization URL generation"""
        from services.oauth_service import OAuthService
        
        oauth_service = OAuthService(db=None)
        url = oauth_service.get_authorization_url("microsoft")
        
        assert "login.microsoftonline.com" in url
        assert "client_id=test-microsoft-client-id" in url
        assert "Mail.Read" in url or "mail.read" in url.lower()
    
    def test_get_zoho_authorization_url(self, mock_settings):
        """Test Zoho authorization URL generation"""
        from services.oauth_service import OAuthService
        
        oauth_service = OAuthService(db=None)
        url = oauth_service.get_authorization_url("zoho")
        
        assert "accounts.zoho.com" in url
        assert "client_id=test-zoho-client-id" in url
    
    def test_unknown_provider_raises_error(self, mock_settings):
        """Test that unknown provider raises error"""
        from services.oauth_service import OAuthService
        
        oauth_service = OAuthService(db=None)
        
        with pytest.raises(ValueError, match="Unknown provider"):
            oauth_service.get_authorization_url("unknown")
    
    @pytest.mark.asyncio
    async def test_exchange_code_google(self, mock_settings):
        """Test exchanging authorization code for tokens (Google)"""
        from services.oauth_service import OAuthService
        
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "test-access-token",
            "refresh_token": "test-refresh-token",
            "expires_in": 3600
        }
        mock_response.raise_for_status = MagicMock()
        
        with patch('httpx.AsyncClient') as mock_client:
            mock_client.return_value.__aenter__.return_value.post = AsyncMock(
                return_value=mock_response
            )
            
            oauth_service = OAuthService(db=None)
            tokens = await oauth_service.exchange_code("google", "test-code")
            
            assert tokens["access_token"] == "test-access-token"
            assert tokens["refresh_token"] == "test-refresh-token"
    
    @pytest.mark.asyncio
    async def test_refresh_token(self, mock_settings):
        """Test refreshing an expired token"""
        from services.oauth_service import OAuthService
        
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "new-access-token",
            "expires_in": 3600
        }
        mock_response.raise_for_status = MagicMock()
        
        with patch('httpx.AsyncClient') as mock_client:
            mock_client.return_value.__aenter__.return_value.post = AsyncMock(
                return_value=mock_response
            )
            
            oauth_service = OAuthService(db=None)
            tokens = await oauth_service.refresh_token("google", "old-refresh-token")
            
            assert tokens["access_token"] == "new-access-token"
    
    @pytest.mark.asyncio
    async def test_get_user_info_google(self, mock_settings):
        """Test getting user info from Google"""
        from services.oauth_service import OAuthService
        
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "id": "12345",
            "email": "test@gmail.com",
            "name": "Test User"
        }
        mock_response.raise_for_status = MagicMock()
        
        with patch('httpx.AsyncClient') as mock_client:
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            oauth_service = OAuthService(db=None)
            user_info = await oauth_service.get_user_info("google", "test-token")
            
            assert user_info["email"] == "test@gmail.com"
            assert user_info["name"] == "Test User"
            assert user_info["provider_user_id"] == "12345"


class TestTokenEncryption:
    """Tests for token encryption utility"""
    
    @pytest.fixture
    def mock_settings(self):
        """Mock settings for encryption"""
        with patch('services.encryption.get_settings') as mock:
            settings = MagicMock()
            settings.secret_key = "test-secret-key-for-encryption"
            settings.encryption_key = ""
            mock.return_value = settings
            yield settings
    
    def test_encrypt_decrypt_roundtrip(self, mock_settings):
        """Test that encryption and decryption work correctly"""
        # Reset singleton
        import services.encryption as enc_module
        enc_module._encryption = None
        
        from services.encryption import get_encryption
        
        encryption = get_encryption()
        original = "my-secret-token-12345"
        
        encrypted = encryption.encrypt(original)
        assert encrypted != original
        assert len(encrypted) > 0
        
        decrypted = encryption.decrypt(encrypted)
        assert decrypted == original
    
    def test_encrypt_empty_string(self, mock_settings):
        """Test encrypting empty string"""
        import services.encryption as enc_module
        enc_module._encryption = None
        
        from services.encryption import get_encryption
        
        encryption = get_encryption()
        result = encryption.encrypt("")
        assert result == ""
    
    def test_decrypt_empty_string(self, mock_settings):
        """Test decrypting empty string"""
        import services.encryption as enc_module
        enc_module._encryption = None
        
        from services.encryption import get_encryption
        
        encryption = get_encryption()
        result = encryption.decrypt("")
        assert result == ""
