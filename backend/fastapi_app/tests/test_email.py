"""
Unit tests for Email service
"""
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
import base64


class TestEmailService:
    """Tests for Email service functionality"""
    
    @pytest.fixture
    def google_email_service(self):
        """Create Email service for Google"""
        from services.email_service import EmailService
        return EmailService("google", "test-access-token")
    
    @pytest.fixture
    def microsoft_email_service(self):
        """Create Email service for Microsoft"""
        from services.email_service import EmailService
        return EmailService("microsoft", "test-access-token")
    
    @pytest.fixture
    def zoho_email_service(self):
        """Create Email service for Zoho"""
        from services.email_service import EmailService
        return EmailService("zoho", "test-access-token")
    
    @pytest.mark.asyncio
    async def test_get_inbox_google(self, google_email_service):
        """Test fetching inbox from Gmail"""
        mock_list_response = MagicMock()
        mock_list_response.json.return_value = {
            "messages": [{"id": "msg1"}, {"id": "msg2"}],
            "resultSizeEstimate": 2
        }
        mock_list_response.raise_for_status = MagicMock()
        
        mock_detail_response = MagicMock()
        mock_detail_response.json.return_value = {
            "id": "msg1",
            "threadId": "thread1",
            "payload": {
                "headers": [
                    {"name": "Subject", "value": "Test Email"},
                    {"name": "From", "value": "sender@example.com"},
                    {"name": "To", "value": "recipient@example.com"}
                ],
                "body": {
                    "data": base64.urlsafe_b64encode(b"<html><body>Test</body></html>").decode()
                },
                "mimeType": "text/html"
            },
            "snippet": "Test snippet"
        }
        mock_detail_response.raise_for_status = MagicMock()
        
        with patch('httpx.AsyncClient') as mock_client:
            mock_instance = AsyncMock()
            mock_instance.get = AsyncMock(side_effect=[
                mock_list_response,
                mock_detail_response,
                mock_detail_response
            ])
            mock_client.return_value.__aenter__.return_value = mock_instance
            
            inbox = await google_email_service.get_inbox(page=1, page_size=20)
            
            assert "messages" in inbox
            assert inbox["page"] == 1
            assert inbox["page_size"] == 20
    
    @pytest.mark.asyncio
    async def test_get_inbox_microsoft(self, microsoft_email_service):
        """Test fetching inbox from Microsoft Graph"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "value": [
                {
                    "id": "msg1",
                    "subject": "Test Email",
                    "from": {"emailAddress": {"address": "sender@example.com"}},
                    "toRecipients": [{"emailAddress": {"address": "recipient@example.com"}}],
                    "receivedDateTime": "2023-01-01T12:00:00Z",
                    "bodyPreview": "Test preview",
                    "hasAttachments": False,
                    "body": {"contentType": "html", "content": "<p>Test</p>"}
                }
            ]
        }
        mock_response.raise_for_status = MagicMock()
        
        with patch('httpx.AsyncClient') as mock_client:
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            inbox = await microsoft_email_service.get_inbox(page=1, page_size=20)
            
            assert "messages" in inbox
            assert len(inbox["messages"]) == 1
            assert inbox["messages"][0]["subject"] == "Test Email"
    
    @pytest.mark.asyncio
    async def test_get_message_google(self, google_email_service):
        """Test fetching a single message from Gmail"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "id": "msg1",
            "threadId": "thread1",
            "payload": {
                "headers": [
                    {"name": "Subject", "value": "Test Subject"},
                    {"name": "From", "value": "sender@example.com"},
                    {"name": "To", "value": "recipient@example.com"},
                    {"name": "Date", "value": "Mon, 1 Jan 2023 12:00:00 +0000"}
                ],
                "parts": [
                    {
                        "mimeType": "text/html",
                        "body": {
                            "data": base64.urlsafe_b64encode(b"<html><body>Hello World</body></html>").decode()
                        }
                    }
                ]
            },
            "snippet": "Hello World"
        }
        mock_response.raise_for_status = MagicMock()
        
        with patch('httpx.AsyncClient') as mock_client:
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            message = await google_email_service.get_message("msg1")
            
            assert message["id"] == "msg1"
            assert message["subject"] == "Test Subject"
            assert "Hello World" in message["body_html"]
    
    @pytest.mark.asyncio
    async def test_send_email_google(self, google_email_service):
        """Test sending email via Gmail"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "id": "sent-msg-id",
            "threadId": "thread-id"
        }
        mock_response.raise_for_status = MagicMock()
        
        with patch('httpx.AsyncClient') as mock_client:
            mock_client.return_value.__aenter__.return_value.post = AsyncMock(
                return_value=mock_response
            )
            
            result = await google_email_service.send_email(
                to=["recipient@example.com"],
                subject="Test Subject",
                body_html="<p>Hello World</p>"
            )
            
            assert result["id"] == "sent-msg-id"
    
    @pytest.mark.asyncio
    async def test_send_email_microsoft(self, microsoft_email_service):
        """Test sending email via Microsoft Graph"""
        mock_response = MagicMock()
        mock_response.status_code = 202
        mock_response.raise_for_status = MagicMock()
        
        with patch('httpx.AsyncClient') as mock_client:
            mock_client.return_value.__aenter__.return_value.post = AsyncMock(
                return_value=mock_response
            )
            
            result = await microsoft_email_service.send_email(
                to=["recipient@example.com"],
                subject="Test Subject",
                body_html="<p>Hello World</p>",
                cc=["cc@example.com"]
            )
            
            assert result["status"] == "sent"
    
    @pytest.mark.asyncio
    async def test_get_attachment_google(self, google_email_service):
        """Test downloading attachment from Gmail"""
        attachment_content = b"file content here"
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "data": base64.urlsafe_b64encode(attachment_content).decode(),
            "size": len(attachment_content)
        }
        mock_response.raise_for_status = MagicMock()
        
        with patch('httpx.AsyncClient') as mock_client:
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            attachment = await google_email_service.get_attachment("msg1", "att1")
            
            assert attachment["data"] == attachment_content
            assert attachment["size"] == len(attachment_content)


class TestEmailServiceHeaders:
    """Test email service authorization headers"""
    
    def test_authorization_header_set(self):
        """Test that authorization header is properly set"""
        from services.email_service import EmailService
        
        service = EmailService("google", "my-test-token")
        assert service.headers["Authorization"] == "Bearer my-test-token"
    
    def test_provider_stored(self):
        """Test that provider is stored correctly"""
        from services.email_service import EmailService
        
        service = EmailService("microsoft", "token")
        assert service.provider == "microsoft"
