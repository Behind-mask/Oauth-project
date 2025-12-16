"""
OAuth Service for handling authentication with Google, Microsoft, and Zoho
"""
import httpx
from datetime import datetime, timedelta
from urllib.parse import urlencode
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from config import get_settings
from models import User, OAuthToken, OAuthProvider
from services.encryption import get_encryption

settings = get_settings()


class OAuthService:
    """Handles OAuth 2.0 flows for all providers"""
    
    # OAuth endpoints
    OAUTH_CONFIGS = {
        "google": {
            "auth_url": "https://accounts.google.com/o/oauth2/v2/auth",
            "token_url": "https://oauth2.googleapis.com/token",
            "userinfo_url": "https://www.googleapis.com/oauth2/v2/userinfo",
            "revoke_url": "https://oauth2.googleapis.com/revoke",
            "scopes": [
                "openid",
                "email",
                "profile",
                "https://www.googleapis.com/auth/gmail.readonly",
                "https://www.googleapis.com/auth/gmail.send",
                "https://www.googleapis.com/auth/gmail.modify"
            ]
        },
        "microsoft": {
            "auth_url": "https://login.microsoftonline.com/{tenant}/oauth2/v2.0/authorize",
            "token_url": "https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token",
            "userinfo_url": "https://graph.microsoft.com/v1.0/me",
            "revoke_url": None,  # Microsoft doesn't have a revoke endpoint
            "scopes": [
                "openid",
                "email",
                "profile",
                "offline_access",
                "User.Read",
                "Mail.Read",
                "Mail.Send",
                "Mail.ReadWrite"
            ]
        },
        "zoho": {
            "auth_url": "https://accounts.zoho.{domain}/oauth/v2/auth",
            "token_url": "https://accounts.zoho.{domain}/oauth/v2/token",
            "userinfo_url": "https://accounts.zoho.{domain}/oauth/user/info",
            "mail_accounts_url": "https://mail.zoho.{domain}/api/accounts",
            "revoke_url": "https://accounts.zoho.{domain}/oauth/v2/token/revoke",
            "scopes": [
                "ZohoMail.messages.READ",
                "ZohoMail.messages.CREATE",
                "ZohoMail.accounts.READ",
                "ZohoMail.folders.READ",
                "aaaserver.profile.READ"
            ]
        }
    }
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.encryption = get_encryption()
    
    def get_authorization_url(self, provider: str) -> str:
        """Generate OAuth authorization URL for a provider"""
        config = self.OAUTH_CONFIGS.get(provider)
        if not config:
            raise ValueError(f"Unknown provider: {provider}")
        
        # Get provider-specific settings
        if provider == "google":
            client_id = settings.google_client_id
            redirect_uri = settings.google_redirect_uri
        elif provider == "microsoft":
            client_id = settings.microsoft_client_id
            redirect_uri = settings.microsoft_redirect_uri
        elif provider == "zoho":
            client_id = settings.zoho_client_id
            redirect_uri = settings.zoho_redirect_uri
        else:
            raise ValueError(f"Unknown provider: {provider}")
        
        # Build authorization URL
        auth_url = config["auth_url"]
        if provider == "microsoft":
            auth_url = auth_url.format(tenant=settings.microsoft_tenant_id)
        elif provider == "zoho":
            auth_url = auth_url.format(domain=settings.zoho_domain)
        
        params = {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": " ".join(config["scopes"]),
            "access_type": "offline",
            "prompt": "consent"
        }
        
        # Provider-specific params
        if provider == "zoho":
            params["access_type"] = "offline"
            # Show consent screen (use incognito browser to login as different user)
            params["prompt"] = "consent"
        
        return f"{auth_url}?{urlencode(params)}"
    
    async def exchange_code(self, provider: str, code: str, api_domain: Optional[str] = None) -> Dict[str, Any]:
        """Exchange authorization code for tokens"""
        config = self.OAUTH_CONFIGS.get(provider)
        if not config:
            raise ValueError(f"Unknown provider: {provider}")
        
        # Get provider-specific settings
        if provider == "google":
            client_id = settings.google_client_id
            client_secret = settings.google_client_secret
            redirect_uri = settings.google_redirect_uri
        elif provider == "microsoft":
            client_id = settings.microsoft_client_id
            client_secret = settings.microsoft_client_secret
            redirect_uri = settings.microsoft_redirect_uri
        elif provider == "zoho":
            client_id = settings.zoho_client_id
            client_secret = settings.zoho_client_secret
            redirect_uri = settings.zoho_redirect_uri
        else:
            raise ValueError(f"Unknown provider: {provider}")
        
        token_url = config["token_url"]
        if provider == "microsoft":
            token_url = token_url.format(tenant=settings.microsoft_tenant_id)
        elif provider == "zoho":
            # Use provided api_domain or fallback to settings
            domain = api_domain or settings.zoho_domain
            token_url = token_url.format(domain=domain)
        
        data = {
            "client_id": client_id,
            "client_secret": client_secret,
            "code": code,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(token_url, data=data)
            response.raise_for_status()
            return response.json()
    
    async def refresh_token(self, provider: str, refresh_token: str, api_domain: Optional[str] = None) -> Dict[str, Any]:
        """Refresh an expired access token"""
        config = self.OAUTH_CONFIGS.get(provider)
        if not config:
            raise ValueError(f"Unknown provider: {provider}")
        
        # Get provider-specific settings
        if provider == "google":
            client_id = settings.google_client_id
            client_secret = settings.google_client_secret
        elif provider == "microsoft":
            client_id = settings.microsoft_client_id
            client_secret = settings.microsoft_client_secret
        elif provider == "zoho":
            client_id = settings.zoho_client_id
            client_secret = settings.zoho_client_secret
        else:
            raise ValueError(f"Unknown provider: {provider}")
        
        token_url = config["token_url"]
        if provider == "microsoft":
            token_url = token_url.format(tenant=settings.microsoft_tenant_id)
        elif provider == "zoho":
            domain = api_domain or settings.zoho_domain
            token_url = token_url.format(domain=domain)
        
        data = {
            "client_id": client_id,
            "client_secret": client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(token_url, data=data)
            response.raise_for_status()
            return response.json()
    
    async def get_user_info(self, provider: str, access_token: str, api_domain: Optional[str] = None) -> Dict[str, Any]:
        """Get user information from the provider"""
        config = self.OAUTH_CONFIGS.get(provider)
        if not config:
            raise ValueError(f"Unknown provider: {provider}")
        
        headers = {"Authorization": f"Bearer {access_token}"}
        
        userinfo_url = config["userinfo_url"]
        if provider == "zoho":
            # Use provided api_domain or fallback to settings
            domain = api_domain or settings.zoho_domain
            userinfo_url = userinfo_url.format(domain=domain)
        
        async with httpx.AsyncClient() as client:
            response = await client.get(userinfo_url, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            # Normalize user info across providers
            if provider == "google":
                return {
                    "email": data.get("email"),
                    "name": data.get("name"),
                    "provider_user_id": data.get("id")
                }
            elif provider == "microsoft":
                return {
                    "email": data.get("mail") or data.get("userPrincipalName"),
                    "name": data.get("displayName"),
                    "provider_user_id": data.get("id")
                }
            elif provider == "zoho":
                # Zoho /oauth/user/info returns: {"ZUID": "...", "Email": "...", "Display_Name": "..."}
                return {
                    "email": data.get("Email"),
                    "name": data.get("Display_Name") or data.get("First_Name"),
                    "provider_user_id": data.get("ZUID")
                }
    
    async def revoke_token(self, provider: str, token: str) -> bool:
        """Revoke an OAuth token"""
        config = self.OAUTH_CONFIGS.get(provider)
        if not config or not config.get("revoke_url"):
            return False
        
        async with httpx.AsyncClient() as client:
            if provider == "google":
                response = await client.post(
                    config["revoke_url"],
                    params={"token": token}
                )
            elif provider == "zoho":
                response = await client.post(
                    config["revoke_url"],
                    params={"token": token}
                )
            else:
                return False
            
            return response.status_code == 200
    
    async def save_tokens(
        self,
        user_id: int,
        provider: str,
        email: str,
        access_token: str,
        refresh_token: Optional[str],
        expires_in: int,
        scopes: str,
        api_domain: Optional[str] = None
    ) -> OAuthToken:
        """Save encrypted OAuth tokens to database"""
        # Encrypt tokens
        encrypted_access = self.encryption.encrypt(access_token)
        encrypted_refresh = self.encryption.encrypt(refresh_token) if refresh_token else None
        
        # Calculate expiration time
        expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
        
        # Check if token exists for this user/email (allows multiple accounts per provider)
        stmt = select(OAuthToken).where(
            OAuthToken.user_id == user_id,
            OAuthToken.email == email
        )
        result = await self.db.execute(stmt)
        existing_token = result.scalar_one_or_none()
        
        if existing_token:
            # Update existing token
            existing_token.access_token = encrypted_access
            if encrypted_refresh:
                existing_token.refresh_token = encrypted_refresh
            existing_token.expires_at = expires_at
            existing_token.scopes = scopes
            existing_token.email = email
            if api_domain:
                existing_token.api_domain = api_domain
            await self.db.flush()
            return existing_token
        else:
            # Create new token
            oauth_token = OAuthToken(
                user_id=user_id,
                provider=OAuthProvider[provider],
                email=email,
                access_token=encrypted_access,
                refresh_token=encrypted_refresh,
                expires_at=expires_at,
                scopes=scopes,
                api_domain=api_domain
            )
            self.db.add(oauth_token)
            await self.db.flush()
            return oauth_token
    
    async def get_valid_token(self, user_id: int, provider: str = None, email: str = None) -> Optional[str]:
        """Get a valid access token, refreshing if necessary.
        
        Args:
            user_id: The user ID
            provider: Provider name (for legacy compatibility, returns first matching token)
            email: Email address (preferred, for multi-account support)
        """
        if email:
            # Multi-account mode: query by email
            stmt = select(OAuthToken).where(
                OAuthToken.user_id == user_id,
                OAuthToken.email == email
            )
        elif provider:
            # Legacy mode: query by provider (returns first token for that provider)
            stmt = select(OAuthToken).where(
                OAuthToken.user_id == user_id,
                OAuthToken.provider == OAuthProvider[provider]
            )
        else:
            return None
        result = await self.db.execute(stmt)
        token_record = result.scalars().first()  # Use first() for multi-account (multiple tokens per provider)
        
        if not token_record:
            return None
        
        # Check if token is expired
        if token_record.expires_at <= datetime.utcnow():
            # Try to refresh
            if token_record.refresh_token:
                try:
                    decrypted_refresh = self.encryption.decrypt(token_record.refresh_token)
                    # Pass stored api_domain for Zoho
                    new_tokens = await self.refresh_token(
                        provider, 
                        decrypted_refresh,
                        api_domain=token_record.api_domain
                    )
                    
                    # Save new tokens (preserve api_domain)
                    await self.save_tokens(
                        user_id=user_id,
                        provider=provider,
                        email=token_record.email,
                        access_token=new_tokens["access_token"],
                        refresh_token=new_tokens.get("refresh_token", decrypted_refresh),
                        expires_in=new_tokens.get("expires_in", 3600),
                        scopes=token_record.scopes,
                        api_domain=token_record.api_domain
                    )
                    
                    return new_tokens["access_token"]
                except Exception:
                    return None
            return None
        
        # Token is still valid
        return self.encryption.decrypt(token_record.access_token)
    
    async def delete_token(self, user_id: int, provider: str = None, email: str = None) -> bool:
        """Delete OAuth token for a user.
        
        Args:
            user_id: The user ID
            provider: Provider name (for legacy compatibility)
            email: Email address (preferred, for multi-account support)
        """
        if email:
            # Multi-account mode: delete by email
            stmt = select(OAuthToken).where(
                OAuthToken.user_id == user_id,
                OAuthToken.email == email
            )
        elif provider:
            # Legacy mode: delete by provider
            stmt = select(OAuthToken).where(
                OAuthToken.user_id == user_id,
                OAuthToken.provider == OAuthProvider[provider]
            )
        else:
            return False
        result = await self.db.execute(stmt)
        token_record = result.scalars().first()  # Use first() for multi-account when querying by provider
        
        if token_record:
            # Try to revoke the token first
            try:
                access_token = self.encryption.decrypt(token_record.access_token)
                await self.revoke_token(provider, access_token)
            except Exception:
                pass  # Continue with deletion even if revocation fails
            
            await self.db.delete(token_record)
            await self.db.flush()
            return True
        
        return False