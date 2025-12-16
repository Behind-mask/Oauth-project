"""
Encryption utilities for OAuth tokens
"""
from cryptography.fernet import Fernet, InvalidToken
from config import get_settings
import base64
import hashlib


class TokenEncryption:
    """Handles encryption and decryption of OAuth tokens"""
    
    def __init__(self):
        settings = get_settings()
        key = settings.encryption_key
        
        if not key:
            # Generate a key from the secret key if no encryption key is provided
            key = base64.urlsafe_b64encode(
                hashlib.sha256(settings.secret_key.encode()).digest()
            ).decode()
        
        # Ensure the key is valid Fernet format
        try:
            self.fernet = Fernet(key.encode() if isinstance(key, str) else key)
        except Exception:
            # If key is invalid, create one from secret_key
            derived_key = base64.urlsafe_b64encode(
                hashlib.sha256(settings.secret_key.encode()).digest()
            )
            self.fernet = Fernet(derived_key)
    
    def encrypt(self, plaintext: str) -> str:
        """Encrypt a plaintext string"""
        if not plaintext:
            return ""
        encrypted = self.fernet.encrypt(plaintext.encode())
        return encrypted.decode()
    
    def decrypt(self, ciphertext: str) -> str:
        """Decrypt a ciphertext string"""
        if not ciphertext:
            return ""
        try:
            decrypted = self.fernet.decrypt(ciphertext.encode())
            return decrypted.decode()
        except InvalidToken:
            raise ValueError("Invalid token or encryption key")


# Singleton instance
_encryption = None


def get_encryption() -> TokenEncryption:
    """Get singleton encryption instance"""
    global _encryption
    if _encryption is None:
        _encryption = TokenEncryption()
    return _encryption
