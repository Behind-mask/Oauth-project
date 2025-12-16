# Zoho OAuth Setup Guide

Follow these steps to set up Zoho OAuth for the OAuth Email Application.

## Prerequisites

- A Zoho account with Zoho Mail access
- Access to Zoho API Console

## Step 1: Access Zoho API Console

1. Go to [Zoho API Console](https://api-console.zoho.com/)
2. Sign in with your Zoho account
3. Click "Add Client"

## Step 2: Create a Server-based Application

1. Select "Server-based Applications"
2. Fill in the details:
   - Client Name: OAuth Email App
   - Homepage URL: `http://localhost:5173`
   - Authorized Redirect URIs: `http://localhost:8000/auth/callback/zoho`
3. Click "Create"

## Step 3: Copy Credentials

After creation, you'll see:
- **Client ID**: Copy this value
- **Client Secret**: Copy this value

## Step 4: Configure Required Scopes

The application requests these scopes:
- `ZohoMail.messages.READ` - Read email messages
- `ZohoMail.messages.CREATE` - Send email messages
- `ZohoMail.accounts.READ` - Access account information

## Step 5: Configure Environment Variables

Add to your `backend/.env` file:

```env
ZOHO_CLIENT_ID=your-client-id
ZOHO_CLIENT_SECRET=your-client-secret
ZOHO_REDIRECT_URI=http://localhost:8000/auth/callback/zoho
# IMPORTANT: Set your Zoho domain based on your account region
ZOHO_DOMAIN=com
```

## Step 6: Data Center Configuration (IMPORTANT)

> ⚠️ **You MUST set `ZOHO_DOMAIN` based on where your Zoho account is hosted!**

Zoho has multiple data centers. Check your Zoho Mail URL to determine your region:

| If Zoho Mail URL is... | Set `ZOHO_DOMAIN` to | Region |
|------------------------|---------------------|--------|
| mail.zoho.**com** | `com` | United States |
| mail.zoho.**in** | `in` | India 🇮🇳 |
| mail.zoho.**eu** | `eu` | Europe |
| mail.zoho.**com.au** | `com.au` | Australia |
| mail.zoho.**jp** | `jp` | Japan |
| mail.zoho.**uk** | `uk` | United Kingdom |
| mail.zoho.**ca** | `ca` | Canada |
| mail.zoho.**sa** | `sa` | Saudi Arabia |

### How to Check Your Region
1. Open [Zoho Mail](https://mail.zoho.com)
2. Look at the URL in your browser
3. Note the domain extension (`.com`, `.in`, `.eu`, etc.)
4. Set `ZOHO_DOMAIN` in your `.env` accordingly

**Example for India:**
```env
ZOHO_DOMAIN=in
```

## Step 7: Authorize the Application

1. Start your application
2. Click "Sign in with Zoho"
3. Authorize the requested permissions
4. You'll be redirected back to your application

## Troubleshooting

### Error: "Invalid client id"
- Verify client ID is correct
- Check if application is active in API Console

### Error: "Invalid redirect uri"
- Ensure redirect URI matches exactly (case-sensitive)
- Check for trailing slashes

### Error: "Invalid scope"
- Verify scopes are correctly formatted
- Ensure Zoho Mail is enabled for your account

### Error: "Access token expired"
- The application automatically refreshes tokens
- If issues persist, re-authenticate

### Error: "No account found"
- Ensure Zoho Mail is set up for your account
- Check if Mail service is enabled in Zoho

## Token Validity

- Access Token: 1 hour
- Refresh Token: Does not expire (unless revoked)

## API Rate Limits

Zoho enforces rate limits:
- 200 API calls per minute per user
- Respect rate limits to avoid temporary blocks

## Production Deployment

For production:

1. Update redirect URIs in API Console:
   ```
   https://yourdomain.com/auth/callback/zoho
   ```

2. Submit for verification if accessing data of organizations other than your own

3. Update your `.env` with production URLs

## Security Notes

- Store credentials securely
- Never expose client secret in frontend code
- Use HTTPS in production
- Implement proper token encryption
- Regularly review API access in Zoho Security settings
