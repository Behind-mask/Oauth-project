"""
Email Routes
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from pydantic import BaseModel
from database import get_db
from models import User, OAuthToken
from services.oauth_service import OAuthService
from services.email_service import EmailService
from config import get_settings
import httpx
import io

router = APIRouter(prefix="/emails", tags=["Emails"])
settings = get_settings()


class SendEmailRequest(BaseModel):
    """Request model for sending email"""
    to: List[str]
    cc: Optional[List[str]] = None
    bcc: Optional[List[str]] = None
    subject: str
    body_html: str


async def get_email_service(
    user_id: int,
    db: AsyncSession
) -> EmailService:
    """Helper to get authenticated email service"""
    from models import OAuthProvider
    
    # Get user and token
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get valid access token
    oauth_service = OAuthService(db)
    access_token = await oauth_service.get_valid_token(user_id, user.provider)
    
    if not access_token:
        raise HTTPException(
            status_code=401,
            detail="No valid access token. Please re-authenticate."
        )
    
    # Get stored api_domain from OAuth token (for Zoho)
    zoho_domain = "com"  # default
    if user.provider == "zoho":
        token_stmt = select(OAuthToken).where(
            OAuthToken.user_id == user_id,
            OAuthToken.provider == OAuthProvider.zoho
        )
        token_result = await db.execute(token_stmt)
        token = token_result.scalars().first()  # Use first() for multi-account
        if token and token.api_domain:
            zoho_domain = token.api_domain
        else:
            # Fallback to environment setting
            zoho_domain = settings.zoho_domain
    
    return EmailService(user.provider, access_token, zoho_domain)


@router.get("/inbox")
async def get_inbox(
    user_id: int,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """
    Fetch inbox emails with pagination.
    """
    email_service = await get_email_service(user_id, db)
    
    try:
        inbox = await email_service.get_inbox(page=page, page_size=page_size)
        return inbox
    except httpx.HTTPStatusError as e:
        # Log the actual API error response
        error_detail = f"API returned {e.response.status_code}: {e.response.text[:500]}"
        print(f"Email API Error: {error_detail}")
        raise HTTPException(status_code=500, detail=error_detail)
    except Exception as e:
        print(f"Email Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch inbox: {str(e)}")


@router.get("/{email_id}")
async def get_email(
    user_id: int,
    email_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a single email with full details.
    """
    email_service = await get_email_service(user_id, db)
    
    try:
        email = await email_service.get_message(email_id)
        return email
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch email: {str(e)}")


@router.get("/{email_id}/attachments/{attachment_id}")
async def get_attachment(
    user_id: int,
    email_id: str,
    attachment_id: str,
    filename: Optional[str] = "attachment",
    db: AsyncSession = Depends(get_db)
):
    """
    Download an email attachment.
    """
    email_service = await get_email_service(user_id, db)
    
    try:
        attachment = await email_service.get_attachment(email_id, attachment_id)
        
        return StreamingResponse(
            io.BytesIO(attachment["data"]),
            media_type="application/octet-stream",
            headers={
                "Content-Disposition": f'attachment; filename="{attachment.get("filename", filename)}"'
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to download attachment: {str(e)}")


@router.post("/send")
async def send_email(
    user_id: int = Form(...),
    to: str = Form(...),
    subject: str = Form(""),
    body_html: str = Form(""),
    cc: Optional[str] = Form(None),
    bcc: Optional[str] = Form(None),
    attachments: Optional[List[UploadFile]] = File(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Send an HTML email with optional attachments.
    """
    email_service = await get_email_service(user_id, db)
    
    # Parse recipients
    to_list = [addr.strip() for addr in to.split(",") if addr.strip()]
    cc_list = [addr.strip() for addr in cc.split(",") if addr.strip()] if cc else None
    bcc_list = [addr.strip() for addr in bcc.split(",") if addr.strip()] if bcc else None
    
    # Process attachments
    attachment_data = None
    if attachments:
        attachment_data = []
        for file in attachments:
            content = await file.read()
            attachment_data.append({
                "filename": file.filename,
                "content": content,
                "content_type": file.content_type
            })
    
    try:
        result = await email_service.send_email(
            to=to_list,
            subject=subject,
            body_html=body_html,
            cc=cc_list,
            bcc=bcc_list,
            attachments=attachment_data
        )
        return {"message": "Email sent successfully", "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")


@router.post("/send-json")
async def send_email_json(
    user_id: int,
    email_data: SendEmailRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Send an HTML email (JSON body, no attachments).
    """
    email_service = await get_email_service(user_id, db)
    
    try:
        result = await email_service.send_email(
            to=email_data.to,
            subject=email_data.subject,
            body_html=email_data.body_html,
            cc=email_data.cc,
            bcc=email_data.bcc
        )
        return {"message": "Email sent successfully", "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")
