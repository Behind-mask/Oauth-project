# Google OAuth Setup Guide

Follow these steps to set up Google OAuth for the OAuth Email Application.

## Prerequisites

- A Google account
- Access to Google Cloud Console

## Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Enter a project name (e.g., "OAuth Email App")
4. Click "Create"

## Step 2: Enable Gmail API

1. In the Cloud Console, go to **APIs & Services** → **Library**
2. Search for "Gmail API"
3. Click on "Gmail API" and then "Enable"

## Step 3: Configure OAuth Consent Screen

1. Go to **APIs & Services** → **OAuth consent screen**
2. Select **External** (or Internal for Google Workspace)
3. Click "Create"
4. Fill in the required fields:
   - App name: OAuth Email App
   - User support email: your email
   - Developer contact: your email
5. Click "Save and Continue"

### Add Scopes

1. Click "Add or Remove Scopes"
2. Add the following scopes:
   - `openid`
   - `email`
   - `profile`
   - `https://www.googleapis.com/auth/gmail.readonly`
   - `https://www.googleapis.com/auth/gmail.send`
   - `https://www.googleapis.com/auth/gmail.modify`
3. Click "Update" then "Save and Continue"

### Add Test Users (for External type)

1. Click "Add Users"
2. Add email addresses of test users
3. Click "Save and Continue"

## Step 4: Create OAuth Credentials

1. Go to **APIs & Services** → **Credentials**
2. Click "Create Credentials" → "OAuth client ID"
3. Select "Web application"
4. Enter a name (e.g., "OAuth Email App Web Client")
5. Add Authorized redirect URIs:
   ```
   http://localhost:8000/auth/callback/google
   ```
6. Click "Create"

## Step 5: Copy Credentials

After creation, you'll see:
- **Client ID**: Copy this value
- **Client Secret**: Copy this value

## Step 6: Configure Environment Variables

Add to your `.env` file:

```env
GOOGLE_CLIENT_ID=your-client-id-here.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret-here
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/callback/google
```

## Step 7: Publish App (Production)

For production use:

1. Go to **OAuth consent screen**
2. Click "Publish App"
3. Submit for Google verification (required for sensitive scopes)

## Troubleshooting

### Error: "Access blocked: This app's request is invalid"
- Verify redirect URI matches exactly
- Ensure all required scopes are added

### Error: "Error 403: access_denied"
- Add user as test user (for External apps)
- Check OAuth consent screen configuration

### Error: "Invalid OAuth scope"
- Enable Gmail API in your project
- Verify scopes in consent screen

## Security Notes

- Never commit client secret to version control
- Use different credentials for development and production
- Regularly rotate your client secret
