# OAuth Email Application

A full-stack OAuth-based email application that allows users to authenticate using Google, Microsoft, or Zoho OAuth, then send and receive HTML emails with attachments.

## Features

- 🔐 **OAuth Authentication**: Google, Microsoft, and Zoho support
- 📧 **Email Management**: View inbox, read emails, download attachments
- ✉️ **Send Emails**: HTML email composer with file attachments
- 🔒 **Secure Token Storage**: Encrypted OAuth tokens in MySQL
- 🔄 **Automatic Token Refresh**: Seamless token refresh when expired
- 🐳 **Docker Support**: Easy deployment with Docker Compose

## Project Structure

```
oauth-project/
├── frontend/                 # React.js frontend
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── contexts/        # Auth context
│   │   ├── pages/           # Page components
│   │   └── services/        # API services
│   └── Dockerfile
├── backend/
│   ├── fastapi_app/         # FastAPI backend (primary)
│   ├── flask_app/           # Flask alternative
│   ├── django_app/          # Django alternative
│   └── Dockerfile
├── database/
│   └── schema.sql           # MySQL schema
├── docs/
│   ├── api.md               # API documentation
│   └── oauth-setup/         # OAuth setup guides
├── docker-compose.yml
└── README.md
```

## Quick Start

### Prerequisites

- Node.js 18+
- Python 3.11+
- MySQL 8.0+
- Docker (optional)

### 1. Clone and Setup

```bash
cd oauth-project
```

### 2. Configure Environment Variables

**Backend:**
```bash
cd backend
cp .env.example .env
# Edit .env with your OAuth credentials
```

**Frontend:**
```bash
cd frontend
cp .env.example .env
```

### 3. Set up OAuth Credentials

Follow the setup guides in `docs/oauth-setup/`:
- [Google OAuth Setup](docs/oauth-setup/google.md)
- [Microsoft OAuth Setup](docs/oauth-setup/microsoft.md)
- [Zoho OAuth Setup](docs/oauth-setup/zoho.md)

### 4. Start the Application

#### Option A: Using Docker (Recommended)

```bash
docker-compose up --build
```

Services will be available at:
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- MySQL: localhost:3306

#### Option B: Manual Setup

**Start MySQL:**
```bash
# Create database and run schema
mysql -u root -p < database/schema.sql
```

**Start Backend (FastAPI):**
```bash
cd backend/fastapi_app
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Start Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Backend Options

The project includes three backend implementations:

### FastAPI (Primary)
```bash
cd backend/fastapi_app
pip install -r requirements.txt
uvicorn main:app --reload
```

### Flask (Alternative)
```bash
cd backend/flask_app
pip install -r requirements.txt
python app.py
```

### Django (Alternative)
```bash
cd backend/django_app
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8000
```

## API Documentation

See [docs/api.md](docs/api.md) for complete API documentation.

### Key Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/login/{provider}` | GET | Initiate OAuth login |
| `/auth/callback/{provider}` | GET | OAuth callback handler |
| `/auth/logout` | POST | Logout and revoke tokens |
| `/auth/status` | GET | Check auth status |
| `/emails/inbox` | GET | Get inbox emails |
| `/emails/{id}` | GET | Get email details |
| `/emails/send` | POST | Send email |

## Security

- **Token Encryption**: OAuth tokens encrypted with Fernet
- **CSRF Protection**: State tokens for OAuth flow
- **XSS Prevention**: DOMPurify for HTML email rendering
- **Environment Variables**: Secrets stored in .env files

### Generate Encryption Key

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

## Running Tests

```bash
cd backend/fastapi_app
pip install pytest pytest-asyncio
pytest tests/ -v
```

## Environment Variables

### Backend (.env)

```env
# Database
DATABASE_URL=mysql+aiomysql://user:password@localhost:3306/oauth_email_app

# Encryption
ENCRYPTION_KEY=your-fernet-key

# Application
SECRET_KEY=your-secret-key
FRONTEND_URL=http://localhost:5173
BACKEND_URL=http://localhost:8000

# Google OAuth
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/callback/google

# Microsoft OAuth
MICROSOFT_CLIENT_ID=your-client-id
MICROSOFT_CLIENT_SECRET=your-client-secret
MICROSOFT_REDIRECT_URI=http://localhost:8000/auth/callback/microsoft
MICROSOFT_TENANT_ID=common

# Zoho OAuth
ZOHO_CLIENT_ID=your-client-id
ZOHO_CLIENT_SECRET=your-client-secret
ZOHO_REDIRECT_URI=http://localhost:8000/auth/callback/zoho
```

### Frontend (.env)

```env
VITE_API_URL=http://localhost:8000
```

## Troubleshooting

### Common Issues

**CORS Errors:**
- Ensure `ALLOWED_ORIGINS` includes your frontend URL
- Check that credentials are enabled in CORS config

**OAuth Redirect Mismatch:**
- Verify redirect URIs match exactly in provider console
- Check for http vs https

**Token Encryption Errors:**
- Generate a fresh encryption key
- Ensure key is valid Fernet format

**Database Connection:**
- Check MySQL is running
- Verify database URL format

## License

This is a demo/development application for educational purposes.
