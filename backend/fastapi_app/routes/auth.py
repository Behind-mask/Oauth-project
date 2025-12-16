"""
Authentication Routes
"""
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from urllib.parse import quote
from config import get_settings
from database import get_db
from models import User, OAuthToken, OAuthProvider
from services.oauth_service import OAuthService
from services.encryption import get_encryption
import secrets

router = APIRouter(prefix="/auth", tags=["Authentication"])
settings = get_settings()

# In-memory state storage for CSRF protection (use Redis in production)
oauth_states = {}


@router.get("/login/{provider}")
async def login(
    provider: str,
    user_id: Optional[int] = Query(None, description="Existing user ID for adding accounts")
):
    """
    Initiate OAuth login flow.
    Redirects to the provider's authorization page.
    If user_id is provided, the new account will be linked to that existing user.
    """
    if provider not in ["google", "microsoft", "zoho"]:
        raise HTTPException(status_code=400, detail=f"Unknown provider: {provider}")
    
    # Generate CSRF state token
    state = secrets.token_urlsafe(32)
    # Store provider and optional existing user_id for multi-account linking
    oauth_states[state] = {
        "provider": provider,
        "user_id": user_id  # None for new users, int for adding accounts
    }
    
    # Create OAuth service (no DB needed for URL generation)
    oauth_service = OAuthService(db=None)
    auth_url = oauth_service.get_authorization_url(provider)
    
    # Add state to URL
    auth_url += f"&state={state}"
    
    return RedirectResponse(url=auth_url)


@router.get("/callback/{provider}")
async def callback(
    provider: str,
    state: str = Query(...),
    code: Optional[str] = Query(None),
    error: Optional[str] = Query(None),
    error_description: Optional[str] = Query(None),
    location: Optional[str] = Query(None),  # Zoho returns this with data center info
    db: AsyncSession = Depends(get_db)
):
    """
    OAuth callback handler.
    Exchanges authorization code for tokens and creates/updates user.
    """
    # Check for OAuth errors (user cancelled or access denied)
    if error:
        error_msg = quote(error_description or error)
        return RedirectResponse(
            url=f"{settings.frontend_url}/login?error={error_msg}"
        )
    
    # Code is required if no error
    if not code:
        return RedirectResponse(
            url=f"{settings.frontend_url}/login?error=no_authorization_code"
        )
    
    # Verify state for CSRF protection
    state_data = oauth_states.get(state)
    if not state_data or state_data.get("provider") != provider:
        raise HTTPException(status_code=400, detail="Invalid state parameter")
    
    # Extract existing user ID if this is adding a new account
    existing_user_id = state_data.get("user_id")
    
    # Remove used state
    del oauth_states[state]
    
    if provider not in ["google", "microsoft", "zoho"]:
        raise HTTPException(status_code=400, detail=f"Unknown provider: {provider}")
    
    try:
        oauth_service = OAuthService(db)
        
        # Detect Zoho API domain from location parameter or server-location header
        api_domain = None
        if provider == "zoho":
            # Zoho returns location like "us", "in", "eu", "au", etc.
            # Map to domain suffix
            zoho_location_map = {
                "us": "com",
                "in": "in",
                "eu": "eu",
                "au": "com.au",
                "jp": "jp",
                "uk": "uk",
                "ca": "ca",
                "sa": "sa",
            }
            if location:
                api_domain = zoho_location_map.get(location.lower(), "com")
            else:
                # Default to environment setting
                api_domain = settings.zoho_domain
        
        # Exchange code for tokens (use detected domain for Zoho)
        token_data = await oauth_service.exchange_code(provider, code, api_domain)
        access_token = token_data.get("access_token")
        refresh_token = token_data.get("refresh_token")
        expires_in = token_data.get("expires_in", 3600)
        
        # Get user info from provider
        user_info = await oauth_service.get_user_info(provider, access_token, api_domain)
        
        if not user_info.get("email"):
            raise HTTPException(status_code=400, detail="Could not get user email from provider")
        
        # Determine which user to associate this account with
        if existing_user_id:
            # Adding account to existing user (multi-account flow)
            stmt = select(User).where(User.id == existing_user_id)
            result = await db.execute(stmt)
            user = result.scalar_one_or_none()
            if not user:
                raise HTTPException(status_code=404, detail="Existing user not found")
        else:
            # Check if user exists by email (first login flow)
            stmt = select(User).where(User.email == user_info["email"])
            result = await db.execute(stmt)
            user = result.scalar_one_or_none()
            
            if not user:
                # Create new user
                user = User(
                    email=user_info["email"],
                    name=user_info.get("name"),
                    provider=provider,
                    provider_user_id=user_info.get("provider_user_id")
                )
                db.add(user)
                await db.flush()
        
        # Save tokens with api_domain for Zoho
        scopes = token_data.get("scope", "")
        await oauth_service.save_tokens(
            user_id=user.id,
            provider=provider,
            email=user_info["email"],
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=expires_in,
            scopes=scopes,
            api_domain=api_domain
        )
        
        await db.commit()
        
        # Redirect to frontend with success
        return RedirectResponse(
            url=f"{settings.frontend_url}/dashboard?user_id={user.id}&provider={provider}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        error_msg = quote(str(e))
        return RedirectResponse(
            url=f"{settings.frontend_url}/login?error={error_msg}"
        )


from pydantic import BaseModel

class LogoutRequest(BaseModel):
    user_id: int
    provider: str = None  # Optional for legacy compatibility
    email: str = None     # Preferred for multi-account support


@router.post("/logout")
async def logout(
    request: LogoutRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Logout user and revoke OAuth tokens.
    Supports email-based logout for multi-account or provider-based for legacy.
    """
    if not request.email and not request.provider:
        raise HTTPException(status_code=400, detail="Either email or provider must be specified")
    
    if request.provider and request.provider not in ["google", "microsoft", "zoho"]:
        raise HTTPException(status_code=400, detail=f"Unknown provider: {request.provider}")
    
    oauth_service = OAuthService(db)
    
    # Delete and revoke token (prefer email if provided)
    deleted = await oauth_service.delete_token(
        user_id=request.user_id, 
        provider=request.provider,
        email=request.email
    )
    await db.commit()
    
    if deleted:
        return {"message": "Successfully logged out and token revoked"}
    else:
        raise HTTPException(status_code=404, detail="No token found for user")


@router.get("/status")
async def get_auth_status(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get current authentication status for a user.
    Returns the first token for status check (user may have multiple accounts).
    """
    # Get user
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get first token (user may have multiple - we just need to confirm they're authenticated)
    stmt = select(OAuthToken).where(OAuthToken.user_id == user_id)
    result = await db.execute(stmt)
    token = result.scalars().first()  # Use first() instead of scalar_one_or_none() for multi-account
    
    if not token:
        return {
            "authenticated": False,
            "user": None
        }
    
    from datetime import datetime
    is_expired = token.expires_at <= datetime.utcnow()
    
    return {
        "authenticated": True,
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "provider": user.provider
        },
        "token_status": {
            "provider": token.provider.value,
            "expires_at": token.expires_at.isoformat(),
            "is_expired": is_expired,
            "status": "expired" if is_expired else "active"
        }
    }


@router.get("/accounts")
async def get_connected_accounts(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get all connected OAuth accounts for a user.
    """
    # Get all tokens for this user
    stmt = select(OAuthToken).where(OAuthToken.user_id == user_id)
    result = await db.execute(stmt)
    tokens = result.scalars().all()
    
    from datetime import datetime
    
    accounts = []
    for token in tokens:
        is_expired = token.expires_at <= datetime.utcnow()
        accounts.append({
            "provider": token.provider.value,
            "email": token.email,
            "expires_at": token.expires_at.isoformat(),
            "is_expired": is_expired,
            "status": "expired" if is_expired else "active"
        })
    
    return {
        "accounts": accounts,
        "count": len(accounts)
    }
