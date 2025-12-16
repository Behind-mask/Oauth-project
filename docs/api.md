# OAuth Email Application - API Documentation

This document describes all API endpoints for the OAuth Email Application.

## Base URL

```
http://localhost:8000
```

## Authentication Endpoints

### Login with OAuth Provider

**Endpoint:** `GET /auth/login/{provider}`

**Description:** Initiates OAuth login flow. Redirects to provider's authorization page.

**Parameters:**
- `provider` (path): One of `google`, `microsoft`, or `zoho`

**Response:** Redirect to OAuth provider

**Example:**
```
GET /auth/login/google
```

---

### OAuth Callback

**Endpoint:** `GET /auth/callback/{provider}`

**Description:** Handles OAuth callback after user authorization.

**Parameters:**
- `provider` (path): One of `google`, `microsoft`, or `zoho`
- `code` (query): Authorization code from provider
- `state` (query): CSRF state token

**Response:** Redirect to frontend with user_id and provider

**Example:**
```
GET /auth/callback/google?code=abc123&state=xyz789
```

---

### Logout

**Endpoint:** `POST /auth/logout`

**Description:** Logs out user and revokes OAuth tokens.

**Request Body:**
```json
{
  "user_id": 1,
  "provider": "google"
}
```

**Response:**
```json
{
  "message": "Successfully logged out and token revoked"
}
```

---

### Authentication Status

**Endpoint:** `GET /auth/status`

**Description:** Get current authentication status for a user.

**Parameters:**
- `user_id` (query): User ID

**Response:**
```json
{
  "authenticated": true,
  "user": {
    "id": 1,
    "email": "user@example.com",
    "name": "John Doe",
    "provider": "google"
  },
  "token_status": {
    "provider": "google",
    "expires_at": "2024-01-15T12:00:00",
    "is_expired": false,
    "status": "active"
  }
}
```

---

## Email Endpoints

### Get Inbox

**Endpoint:** `GET /emails/inbox`

**Description:** Fetch inbox emails with pagination.

**Parameters:**
- `user_id` (query): User ID
- `page` (query, optional): Page number (default: 1)
- `page_size` (query, optional): Items per page (default: 20)

**Response:**
```json
{
  "messages": [
    {
      "id": "message-id-123",
      "subject": "Hello World",
      "from": "sender@example.com",
      "to": ["recipient@example.com"],
      "date": "2024-01-15T10:30:00Z",
      "snippet": "This is a preview...",
      "has_attachments": false
    }
  ],
  "total": 100,
  "page": 1,
  "page_size": 20
}
```

---

### Get Email Details

**Endpoint:** `GET /emails/{email_id}`

**Description:** Get a single email with full details.

**Parameters:**
- `email_id` (path): Email message ID
- `user_id` (query): User ID

**Response:**
```json
{
  "id": "message-id-123",
  "subject": "Hello World",
  "from": "sender@example.com",
  "to": ["recipient@example.com"],
  "cc": [],
  "date": "2024-01-15T10:30:00Z",
  "body_html": "<html><body><p>Hello!</p></body></html>",
  "body_text": "Hello!",
  "snippet": "Hello!",
  "attachments": [
    {
      "id": "attachment-id",
      "filename": "document.pdf",
      "mime_type": "application/pdf",
      "size": 102400
    }
  ]
}
```

---

### Download Attachment

**Endpoint:** `GET /emails/{email_id}/attachments/{attachment_id}`

**Description:** Download an email attachment.

**Parameters:**
- `email_id` (path): Email message ID
- `attachment_id` (path): Attachment ID
- `user_id` (query): User ID
- `filename` (query, optional): Suggested filename

**Response:** Binary file download

---

### Send Email

**Endpoint:** `POST /emails/send`

**Description:** Send an HTML email with optional attachments.

**Content-Type:** `multipart/form-data`

**Form Data:**
- `user_id` (required): User ID
- `to` (required): Comma-separated recipient emails
- `subject` (required): Email subject
- `body_html` (required): HTML email body
- `cc` (optional): Comma-separated CC emails
- `bcc` (optional): Comma-separated BCC emails
- `attachments` (optional): File attachments (multiple allowed)

**Response:**
```json
{
  "message": "Email sent successfully",
  "result": {
    "id": "sent-message-id"
  }
}
```

---

### Send Email (JSON)

**Endpoint:** `POST /emails/send-json`

**Description:** Send an HTML email without attachments (JSON body).

**Request Body:**
```json
{
  "to": ["recipient@example.com"],
  "cc": ["cc@example.com"],
  "bcc": [],
  "subject": "Hello",
  "body_html": "<p>Hello World</p>"
}
```

**Parameters:**
- `user_id` (query): User ID

**Response:**
```json
{
  "message": "Email sent successfully",
  "result": {}
}
```

---

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common HTTP Status Codes

| Status Code | Description |
|-------------|-------------|
| 200 | Success |
| 400 | Bad Request - Invalid parameters |
| 401 | Unauthorized - Invalid or expired token |
| 404 | Not Found - Resource doesn't exist |
| 500 | Internal Server Error |

---

## Provider-Specific Notes

### Google (Gmail API)
- Uses Gmail REST API v1
- Supports full HTML emails with inline images
- Attachments up to 25MB

### Microsoft (Graph API)
- Uses Microsoft Graph API v1.0
- Supports HTML with Office formatting
- Attachments up to 25MB (larger via upload session)

### Zoho (Mail API)
- Uses Zoho Mail API
- Supports HTML emails
- Account ID is automatically retrieved
