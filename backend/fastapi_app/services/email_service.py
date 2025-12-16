"""
Email Service for handling email operations with Gmail, Microsoft Graph, and Zoho APIs
"""
import base64
import httpx
from typing import Optional, Dict, Any, List
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import json


class EmailService:
    """Handles email operations for all providers"""
    
    # API endpoints
    API_ENDPOINTS = {
        "google": {
            "messages": "https://gmail.googleapis.com/gmail/v1/users/me/messages",
            "message": "https://gmail.googleapis.com/gmail/v1/users/me/messages/{message_id}",
            "attachment": "https://gmail.googleapis.com/gmail/v1/users/me/messages/{message_id}/attachments/{attachment_id}",
            "send": "https://gmail.googleapis.com/gmail/v1/users/me/messages/send"
        },
        "microsoft": {
            "messages": "https://graph.microsoft.com/v1.0/me/messages",
            "message": "https://graph.microsoft.com/v1.0/me/messages/{message_id}",
            "attachment": "https://graph.microsoft.com/v1.0/me/messages/{message_id}/attachments/{attachment_id}",
            "send": "https://graph.microsoft.com/v1.0/me/sendMail"
        },
        "zoho": {
            "accounts": "https://mail.zoho.{domain}/api/accounts",
            "folders": "https://mail.zoho.{domain}/api/accounts/{account_id}/folders",
            "messages": "https://mail.zoho.{domain}/api/accounts/{account_id}/messages/view",
            "message": "https://mail.zoho.{domain}/api/accounts/{account_id}/folders/{folder_id}/messages/{message_id}/details",
            "message_content": "https://mail.zoho.{domain}/api/accounts/{account_id}/folders/{folder_id}/messages/{message_id}/content",
            "attachment_list": "https://mail.zoho.{domain}/api/accounts/{account_id}/folders/{folder_id}/messages/{message_id}/attachmentinfo",
            "attachment": "https://mail.zoho.{domain}/api/accounts/{account_id}/folders/{folder_id}/messages/{message_id}/attachments/{attachment_id}",
            "attachment_upload": "https://mail.zoho.{domain}/api/accounts/{account_id}/messages/attachments",
            "send": "https://mail.zoho.{domain}/api/accounts/{account_id}/messages"
        }
    }
    
    def __init__(self, provider: str, access_token: str, zoho_domain: str = "com"):
        self.provider = provider
        self.access_token = access_token
        self.zoho_domain = zoho_domain
        self.headers = {"Authorization": f"Bearer {access_token}"}
        self._zoho_account_id = None
        self._zoho_email_address = None
        self._zoho_inbox_folder_id = None
    
    def _format_zoho_url(self, url_template: str, **kwargs) -> str:
        """Format Zoho URL with domain and other parameters"""
        return url_template.format(domain=self.zoho_domain, **kwargs)
    
    async def _get_zoho_account_id(self) -> str:
        """Get Zoho account ID for API calls"""
        if self._zoho_account_id:
            return self._zoho_account_id
        
        url = self._format_zoho_url(self.API_ENDPOINTS["zoho"]["accounts"])
        print(f"Fetching Zoho accounts from: {url}")
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers)
            print(f"Zoho accounts response: {response.status_code} - {response.text[:500]}")
            
            if response.status_code != 200:
                raise ValueError(f"Zoho API error ({response.status_code}): {response.text[:200]}")
            
            data = response.json()
            accounts = data.get("data", [])
            if accounts:
                self._zoho_account_id = accounts[0].get("accountId")
                # Get email address from the account data
                email_addresses = accounts[0].get("emailAddress", [])
                if email_addresses:
                    self._zoho_email_address = email_addresses[0].get("mailId")
                else:
                    self._zoho_email_address = accounts[0].get("incomingUserName")
                print(f"Got Zoho account ID: {self._zoho_account_id}, email: {self._zoho_email_address}")
                return self._zoho_account_id
            raise ValueError("No Zoho Mail account found. Please ensure Zoho Mail is enabled for your account.")
    
    async def _get_zoho_inbox_folder_id(self) -> str:
        """Get Zoho inbox folder ID for API calls"""
        if self._zoho_inbox_folder_id:
            return self._zoho_inbox_folder_id
        
        account_id = await self._get_zoho_account_id()
        url = self._format_zoho_url(self.API_ENDPOINTS["zoho"]["folders"], account_id=account_id)
        print(f"Fetching Zoho folders from: {url}")
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers)
            print(f"Zoho folders response: {response.status_code} - {response.text[:500]}")
            
            if response.status_code != 200:
                raise ValueError(f"Zoho folders API error ({response.status_code}): {response.text[:200]}")
            
            data = response.json()
            folders = data.get("data", [])
            for folder in folders:
                folder_name = folder.get("folderName", "").lower()
                if folder_name == "inbox":
                    self._zoho_inbox_folder_id = folder.get("folderId")
                    print(f"Got Zoho inbox folder ID: {self._zoho_inbox_folder_id}")
                    return self._zoho_inbox_folder_id
            
            # Fallback: use first folder or raise error
            if folders:
                self._zoho_inbox_folder_id = folders[0].get("folderId")
                print(f"Using first folder as inbox: {self._zoho_inbox_folder_id}")
                return self._zoho_inbox_folder_id
            raise ValueError("No Zoho Mail folders found.")
    
    async def get_inbox(
        self,
        page: int = 1,
        page_size: int = 20,
        folder: str = "INBOX"
    ) -> Dict[str, Any]:
        """Fetch inbox emails with pagination"""
        
        async with httpx.AsyncClient() as client:
            if self.provider == "google":
                # Gmail API
                params = {
                    "maxResults": page_size,
                    "labelIds": folder,
                    "q": "in:inbox"
                }
                if page > 1:
                    # Would need to track page tokens for proper pagination
                    pass
                
                response = await client.get(
                    self.API_ENDPOINTS["google"]["messages"],
                    headers=self.headers,
                    params=params
                )
                response.raise_for_status()
                data = response.json()
                
                # Get message details
                messages = []
                for msg in data.get("messages", []):
                    msg_detail = await self.get_message(msg["id"])
                    messages.append(msg_detail)
                
                return {
                    "messages": messages,
                    "total": data.get("resultSizeEstimate", len(messages)),
                    "page": page,
                    "page_size": page_size,
                    "next_page_token": data.get("nextPageToken")
                }
            
            elif self.provider == "microsoft":
                # Microsoft Graph API
                # First test token with /me endpoint
                me_response = await client.get(
                    "https://graph.microsoft.com/v1.0/me",
                    headers=self.headers
                )
                print(f"Microsoft /me response: {me_response.status_code}")
                if me_response.status_code != 200:
                    print(f"/me error: {me_response.text}")
                else:
                    print(f"/me success: {me_response.json().get('displayName')}")
                
                skip = (page - 1) * page_size
                params = {
                    "$top": page_size,
                    "$skip": skip,
                    "$orderby": "receivedDateTime desc",
                    "$select": "id,subject,from,toRecipients,receivedDateTime,bodyPreview,hasAttachments,body"
                }
                
                print(f"Microsoft API request to: {self.API_ENDPOINTS['microsoft']['messages']}")
                print(f"Headers: Authorization=Bearer {self.access_token[:50]}...")
                
                response = await client.get(
                    self.API_ENDPOINTS["microsoft"]["messages"],
                    headers=self.headers,
                    params=params
                )
                
                if response.status_code != 200:
                    print(f"Microsoft API error: {response.status_code}")
                    print(f"Response headers: {dict(response.headers)}")
                    print(f"Response body: {response.text[:1000] if response.text else 'EMPTY'}")
                
                response.raise_for_status()
                data = response.json()
                
                messages = []
                for msg in data.get("value", []):
                    messages.append({
                        "id": msg["id"],
                        "subject": msg.get("subject", "(No Subject)"),
                        "from": msg.get("from", {}).get("emailAddress", {}).get("address"),
                        "to": [r.get("emailAddress", {}).get("address") for r in msg.get("toRecipients", [])],
                        "date": msg.get("receivedDateTime"),
                        "snippet": msg.get("bodyPreview"),
                        "body_html": msg.get("body", {}).get("content") if msg.get("body", {}).get("contentType") == "html" else None,
                        "has_attachments": msg.get("hasAttachments", False)
                    })
                
                return {
                    "messages": messages,
                    "total": data.get("@odata.count", len(messages)),
                    "page": page,
                    "page_size": page_size
                }
            
            elif self.provider == "zoho":
                # Zoho Mail API - defaults to inbox, no folderId needed
                account_id = await self._get_zoho_account_id()
                params = {
                    "limit": page_size,
                    "start": (page - 1) * page_size
                }
                
                url = self._format_zoho_url(self.API_ENDPOINTS["zoho"]["messages"], account_id=account_id)
                response = await client.get(url, headers=self.headers, params=params)
                response.raise_for_status()
                data = response.json()
                
                messages = []
                for msg in data.get("data", []):
                    messages.append({
                        "id": msg.get("messageId"),
                        "subject": msg.get("subject", "(No Subject)"),
                        "from": msg.get("sender"),
                        "to": msg.get("toAddress", "").split(","),
                        "date": msg.get("receivedTime"),
                        "snippet": msg.get("summary"),
                        "has_attachments": msg.get("hasAttachment", False)
                    })
                
                return {
                    "messages": messages,
                    "total": data.get("totalCount", len(messages)),
                    "page": page,
                    "page_size": page_size
                }
    
    async def get_message(self, message_id: str) -> Dict[str, Any]:
        """Get a single email message with full details"""
        
        async with httpx.AsyncClient() as client:
            if self.provider == "google":
                url = self.API_ENDPOINTS["google"]["message"].format(message_id=message_id)
                params = {"format": "full"}
                
                response = await client.get(url, headers=self.headers, params=params)
                response.raise_for_status()
                data = response.json()
                
                # Parse Gmail message format
                headers_dict = {h["name"].lower(): h["value"] for h in data.get("payload", {}).get("headers", [])}
                
                # Extract body
                body_html = None
                body_text = None
                attachments = []
                
                def parse_parts(parts):
                    nonlocal body_html, body_text, attachments
                    for part in parts:
                        mime_type = part.get("mimeType", "")
                        if mime_type == "text/html":
                            body_data = part.get("body", {}).get("data", "")
                            if body_data:
                                body_html = base64.urlsafe_b64decode(body_data).decode("utf-8", errors="ignore")
                        elif mime_type == "text/plain" and not body_html:
                            body_data = part.get("body", {}).get("data", "")
                            if body_data:
                                body_text = base64.urlsafe_b64decode(body_data).decode("utf-8", errors="ignore")
                        elif part.get("filename"):
                            attachments.append({
                                "id": part.get("body", {}).get("attachmentId"),
                                "filename": part.get("filename"),
                                "mime_type": mime_type,
                                "size": part.get("body", {}).get("size", 0)
                            })
                        if part.get("parts"):
                            parse_parts(part["parts"])
                
                payload = data.get("payload", {})
                if payload.get("parts"):
                    parse_parts(payload["parts"])
                elif payload.get("body", {}).get("data"):
                    body_data = payload["body"]["data"]
                    if payload.get("mimeType") == "text/html":
                        body_html = base64.urlsafe_b64decode(body_data).decode("utf-8", errors="ignore")
                    else:
                        body_text = base64.urlsafe_b64decode(body_data).decode("utf-8", errors="ignore")
                
                return {
                    "id": data["id"],
                    "thread_id": data.get("threadId"),
                    "subject": headers_dict.get("subject", "(No Subject)"),
                    "from": headers_dict.get("from"),
                    "to": headers_dict.get("to", "").split(","),
                    "cc": headers_dict.get("cc", "").split(",") if headers_dict.get("cc") else [],
                    "date": headers_dict.get("date"),
                    "body_html": body_html,
                    "body_text": body_text,
                    "snippet": data.get("snippet"),
                    "attachments": attachments
                }
            
            elif self.provider == "microsoft":
                url = self.API_ENDPOINTS["microsoft"]["message"].format(message_id=message_id)
                params = {"$expand": "attachments"}
                
                response = await client.get(url, headers=self.headers, params=params)
                response.raise_for_status()
                data = response.json()
                
                attachments = []
                for att in data.get("attachments", []):
                    attachments.append({
                        "id": att.get("id"),
                        "filename": att.get("name"),
                        "mime_type": att.get("contentType"),
                        "size": att.get("size", 0)
                    })
                
                body = data.get("body", {})
                body_html = body.get("content") if body.get("contentType") == "html" else None
                body_text = body.get("content") if body.get("contentType") == "text" else None
                
                return {
                    "id": data["id"],
                    "subject": data.get("subject", "(No Subject)"),
                    "from": data.get("from", {}).get("emailAddress", {}).get("address"),
                    "to": [r.get("emailAddress", {}).get("address") for r in data.get("toRecipients", [])],
                    "cc": [r.get("emailAddress", {}).get("address") for r in data.get("ccRecipients", [])],
                    "date": data.get("receivedDateTime"),
                    "body_html": body_html,
                    "body_text": body_text,
                    "snippet": data.get("bodyPreview"),
                    "attachments": attachments
                }
            
            elif self.provider == "zoho":
                account_id = await self._get_zoho_account_id()
                folder_id = await self._get_zoho_inbox_folder_id()
                
                # Get message details (subject, from, attachments, etc.)
                details_url = self._format_zoho_url(
                    self.API_ENDPOINTS["zoho"]["message"],
                    account_id=account_id,
                    folder_id=folder_id,
                    message_id=message_id
                )
                
                print(f"Zoho get message details URL: {details_url}")
                response = await client.get(details_url, headers=self.headers)
                print(f"Zoho get message details response: {response.status_code} - {response.text[:500]}")
                
                if response.status_code != 200:
                    raise ValueError(f"Zoho get message failed ({response.status_code}): {response.text[:300]}")
                
                data = response.json().get("data", {})
                print(f"Zoho message data keys: {list(data.keys())}")
                print(f"Zoho message data: {data}")
                
                # Also fetch content for the HTML body
                content_url = self._format_zoho_url(
                    self.API_ENDPOINTS["zoho"]["message_content"],
                    account_id=account_id,
                    folder_id=folder_id,
                    message_id=message_id
                )
                print(f"Zoho get message content URL: {content_url}")
                content_response = await client.get(content_url, headers=self.headers)
                print(f"Zoho get message content response: {content_response.status_code}")
                
                body_html = None
                if content_response.status_code == 200:
                    content_data = content_response.json().get("data", {})
                    body_html = content_data.get("content")
                
                # Fetch attachments if the message has any
                attachments = []
                if data.get("hasAttachment") == "1":
                    attachment_list_url = self._format_zoho_url(
                        self.API_ENDPOINTS["zoho"]["attachment_list"],
                        account_id=account_id,
                        folder_id=folder_id,
                        message_id=message_id
                    )
                    print(f"Zoho get attachments URL: {attachment_list_url}")
                    att_response = await client.get(attachment_list_url, headers=self.headers)
                    print(f"Zoho attachments response: {att_response.status_code} - {att_response.text[:500]}")
                    
                    if att_response.status_code == 200:
                        att_data = att_response.json().get("data", {})
                        for att in att_data.get("attachments", []):
                            attachments.append({
                                "id": att.get("attachmentId"),
                                "filename": att.get("attachmentName"),
                                "mime_type": att.get("contentType"),
                                "size": att.get("attachmentSize", 0)
                            })
                        print(f"Found {len(attachments)} attachments")
                
                return {
                    "id": str(data.get("messageId")),
                    "subject": data.get("subject", "(No Subject)"),
                    "from": data.get("fromAddress"),
                    "to": data.get("toAddress", "").split(",") if data.get("toAddress") else [],
                    "cc": data.get("ccAddress", "").split(",") if data.get("ccAddress") else [],
                    "date": data.get("receivedTime"),
                    "body_html": body_html,
                    "body_text": data.get("content"),
                    "snippet": data.get("summary"),
                    "attachments": attachments
                }
    
    async def get_attachment(self, message_id: str, attachment_id: str) -> Dict[str, Any]:
        """Download an email attachment"""
        
        async with httpx.AsyncClient() as client:
            if self.provider == "google":
                url = self.API_ENDPOINTS["google"]["attachment"].format(
                    message_id=message_id,
                    attachment_id=attachment_id
                )
                
                response = await client.get(url, headers=self.headers)
                response.raise_for_status()
                data = response.json()
                
                return {
                    "data": base64.urlsafe_b64decode(data.get("data", "")),
                    "size": data.get("size", 0)
                }
            
            elif self.provider == "microsoft":
                url = self.API_ENDPOINTS["microsoft"]["attachment"].format(
                    message_id=message_id,
                    attachment_id=attachment_id
                )
                
                response = await client.get(url, headers=self.headers)
                response.raise_for_status()
                data = response.json()
                
                content = data.get("contentBytes", "")
                return {
                    "data": base64.b64decode(content) if content else b"",
                    "size": data.get("size", 0),
                    "filename": data.get("name"),
                    "content_type": data.get("contentType")
                }
            
            elif self.provider == "zoho":
                account_id = await self._get_zoho_account_id()
                folder_id = await self._get_zoho_inbox_folder_id()
                url = self._format_zoho_url(
                    self.API_ENDPOINTS["zoho"]["attachment"],
                    account_id=account_id,
                    folder_id=folder_id,
                    message_id=message_id,
                    attachment_id=attachment_id
                )
                
                response = await client.get(url, headers=self.headers)
                response.raise_for_status()
                
                return {
                    "data": response.content,
                    "size": len(response.content)
                }
    
    async def send_email(
        self,
        to: List[str],
        subject: str,
        body_html: str,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Send an HTML email with optional attachments"""
        
        async with httpx.AsyncClient() as client:
            if self.provider == "google":
                # Build MIME message
                message = MIMEMultipart()
                message["to"] = ", ".join(to)
                message["subject"] = subject
                if cc:
                    message["cc"] = ", ".join(cc)
                if bcc:
                    message["bcc"] = ", ".join(bcc)
                
                # Add HTML body
                message.attach(MIMEText(body_html, "html"))
                
                # Add attachments
                if attachments:
                    for att in attachments:
                        part = MIMEBase("application", "octet-stream")
                        part.set_payload(att["content"])
                        encoders.encode_base64(part)
                        part.add_header(
                            "Content-Disposition",
                            f"attachment; filename={att['filename']}"
                        )
                        message.attach(part)
                
                # Encode message
                raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
                
                response = await client.post(
                    self.API_ENDPOINTS["google"]["send"],
                    headers=self.headers,
                    json={"raw": raw}
                )
                response.raise_for_status()
                return response.json()
            
            elif self.provider == "microsoft":
                # Build Microsoft Graph message
                recipients = [{"emailAddress": {"address": addr}} for addr in to]
                cc_recipients = [{"emailAddress": {"address": addr}} for addr in (cc or [])]
                bcc_recipients = [{"emailAddress": {"address": addr}} for addr in (bcc or [])]
                
                mail_body = {
                    "message": {
                        "subject": subject,
                        "body": {
                            "contentType": "HTML",
                            "content": body_html
                        },
                        "toRecipients": recipients,
                        "ccRecipients": cc_recipients,
                        "bccRecipients": bcc_recipients
                    }
                }
                
                # Add attachments
                if attachments:
                    mail_body["message"]["attachments"] = [
                        {
                            "@odata.type": "#microsoft.graph.fileAttachment",
                            "name": att["filename"],
                            "contentType": att.get("content_type", "application/octet-stream"),
                            "contentBytes": base64.b64encode(att["content"]).decode()
                        }
                        for att in attachments
                    ]
                
                response = await client.post(
                    self.API_ENDPOINTS["microsoft"]["send"],
                    headers={**self.headers, "Content-Type": "application/json"},
                    json=mail_body
                )
                response.raise_for_status()
                return {"status": "sent"}
            
            elif self.provider == "zoho":
                account_id = await self._get_zoho_account_id()
                url = self._format_zoho_url(
                    self.API_ENDPOINTS["zoho"]["send"],
                    account_id=account_id
                )
                
                mail_body = {
                    "fromAddress": self._zoho_email_address,
                    "toAddress": ", ".join(to),
                    "subject": subject,
                    "content": body_html,
                    "mailFormat": "html"
                }
                
                if cc:
                    mail_body["ccAddress"] = ", ".join(cc)
                if bcc:
                    mail_body["bccAddress"] = ", ".join(bcc)
                
                # Upload attachments if any
                if attachments:
                    uploaded_attachments = []
                    upload_url = self._format_zoho_url(
                        self.API_ENDPOINTS["zoho"]["attachment_upload"],
                        account_id=account_id
                    )
                    
                    for att in attachments:
                        # Upload each attachment using raw file method
                        filename = att.get("filename", "attachment")
                        content = att.get("content", b"")
                        
                        # URL encode the filename for the query parameter
                        from urllib.parse import quote
                        encoded_filename = quote(filename)
                        
                        print(f"Uploading attachment: {filename} ({len(content)} bytes)")
                        
                        upload_response = await client.post(
                            f"{upload_url}?fileName={encoded_filename}",
                            headers={
                                "Authorization": f"Bearer {self.access_token}",
                                "Content-Type": "application/octet-stream"
                            },
                            content=content
                        )
                        
                        print(f"Zoho attachment upload response: {upload_response.status_code} - {upload_response.text[:300]}")
                        
                        if upload_response.status_code == 200:
                            upload_data = upload_response.json().get("data", {})
                            uploaded_attachments.append({
                                "storeName": upload_data.get("storeName"),
                                "attachmentPath": upload_data.get("attachmentPath"),
                                "attachmentName": upload_data.get("attachmentName")
                            })
                    
                    if uploaded_attachments:
                        mail_body["attachments"] = uploaded_attachments
                        print(f"Added {len(uploaded_attachments)} attachments to email")
                
                print(f"Zoho send email URL: {url}")
                print(f"Zoho send email body: {mail_body}")
                
                response = await client.post(
                    url,
                    headers={**self.headers, "Content-Type": "application/json"},
                    json=mail_body
                )
                
                print(f"Zoho send response: {response.status_code} - {response.text[:500]}")
                
                if response.status_code != 200:
                    raise ValueError(f"Zoho send failed ({response.status_code}): {response.text[:300]}")
                
                return response.json()
