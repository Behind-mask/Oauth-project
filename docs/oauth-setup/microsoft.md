# Microsoft OAuth Setup Guide (Updated December 2024)

Follow these steps to set up Microsoft OAuth for the OAuth Email Application using Microsoft Entra ID (formerly Azure Active Directory).

## Prerequisites

- A Microsoft account or Microsoft Entra ID (Azure AD) account
- Access to [Microsoft Entra Admin Center](https://entra.microsoft.com/) or [Azure Portal](https://portal.azure.com/)

## Step 1: Create an App Registration in Microsoft Entra ID

1. Go to [Microsoft Entra Admin Center](https://entra.microsoft.com/)
   - Alternatively: [Azure Portal](https://portal.azure.com/) → **Microsoft Entra ID**
2. In the left menu, expand **Identity** → **Applications** → **App registrations**
3. Click **"+ New registration"**
4. Fill in the details:
   - **Name**: OAuth Email App (or your preferred name)
   - **Supported account types**: Choose based on your needs:
     | Option | Use Case |
     |--------|----------|
     | Accounts in this organizational directory only | Single-tenant (your org only) |
     | Accounts in any organizational directory | Multi-tenant (any Microsoft 365 org) |
     | Accounts in any organizational directory and personal Microsoft accounts | Broadest access (personal + work) |
   - **Redirect URI**: 
     - Platform: **Web**
     - URL: `http://localhost:8000/auth/callback/microsoft`
5. Click **"Register"**
6. **Copy and save** the following from the Overview page:
   - **Application (client) ID**
   - **Directory (tenant) ID**

## Step 2: Create Client Secret

> ⚠️ **Important**: Copy the secret value immediately - it's only shown once!

1. In your app registration, go to **Certificates & secrets**
2. Under "Client secrets", click **"+ New client secret"**
3. Add a description (e.g., "OAuth Email App Secret")
4. Select expiration (recommended: 24 months)
5. Click **"Add"**
6. **Immediately copy the "Value"** column (NOT the "Secret ID")

## Step 3: Configure API Permissions

1. Go to **API permissions** in your app registration
2. Click **"+ Add a permission"**
3. Select **"Microsoft Graph"**
4. Choose **"Delegated permissions"**
5. Search and add these permissions:

   | Permission | Purpose |
   |------------|---------|
   | `openid` | OpenID Connect sign-in |
   | `email` | Access user email address |
   | `profile` | Access user profile info |
   | `offline_access` | Required for refresh tokens |
   | `User.Read` | Read user profile (required for `/me` endpoint) |
   | `Mail.Read` | Read user's mailbox |
   | `Mail.Send` | Send emails on user's behalf |
   | `Mail.ReadWrite` | Full mailbox access (optional) |

6. Click **"Add permissions"**

### Grant Admin Consent (Required for Organizational Accounts)

If you're setting this up for an organization:

1. On the API permissions page, click **"Grant admin consent for [Your Organization]"**
2. Click **"Yes"** to confirm
3. All permissions should now show a green checkmark ✅

> **Note**: For personal Microsoft accounts, users will consent individually during login.

## Step 4: Configure Environment Variables

Add to your `backend/.env` file:

```env
# Microsoft OAuth (Entra ID)
MICROSOFT_CLIENT_ID=your-application-client-id
MICROSOFT_CLIENT_SECRET=your-client-secret-VALUE
MICROSOFT_REDIRECT_URI=http://localhost:8000/auth/callback/microsoft
MICROSOFT_TENANT_ID=common
```

### Tenant ID Options

| Value | Description |
|-------|-------------|
| `common` | Any Microsoft account (personal or organizational) |
| `organizations` | Only work/school accounts (any Microsoft 365 org) |
| `consumers` | Only personal Microsoft accounts (@outlook.com, @hotmail.com) |
| `{your-tenant-id}` | Specific organization only (most restrictive) |

## Step 5: Configure Redirect URIs (Production)

For production deployment, add your production URL:

1. Go to **Authentication** in your app registration
2. Under "Web" → "Redirect URIs", click **"Add URI"**
3. Add your production redirect:
   ```
   https://yourdomain.com/auth/callback/microsoft
   ```
4. Click **"Save"**

## Troubleshooting

### Error: "AADSTS50011: The reply URL specified in the request does not match"
- **Cause**: Redirect URI mismatch
- **Fix**: Ensure `MICROSOFT_REDIRECT_URI` in `.env` exactly matches what's registered in Entra ID (including http/https and trailing slashes)

### Error: "AADSTS700016: Application not found"
- **Cause**: Wrong tenant ID or client ID
- **Fix**: Verify `MICROSOFT_CLIENT_ID` and `MICROSOFT_TENANT_ID` are correct

### Error: "AADSTS65001: The user or administrator has not consented"
- **Cause**: Required permissions not granted
- **Fix**: 
  1. Go to API permissions
  2. Click "Grant admin consent" (for org accounts)
  3. For personal accounts, try logging in again and accept the consent prompt

### Error: "AADSTS7000215: Invalid client secret"
- **Cause**: Client secret is incorrect or expired
- **Fix**: Create a new client secret and update your `.env` file

### Error: "401 Unauthorized" on token endpoint
- **Cause**: Invalid client credentials
- **Fix**: Double-check that you copied the secret **Value** (not the Secret ID)

### Error: "403 Forbidden" on Graph API calls
- **Cause**: Missing or unconented API permissions
- **Fix**:
  1. Verify `User.Read`, `Mail.Read`, `Mail.Send` permissions are added
  2. Grant admin consent if using organizational accounts
  3. **Re-authenticate** after adding new permissions (old tokens don't have new scopes)

### Error: "MailboxNotEnabledForRESTAPI"
- **Cause**: The mailbox type doesn't support Graph API
- **Fix**: This account type may not support REST API access. Use a standard Microsoft 365 mailbox.

## Token Refresh

- **Access tokens**: Valid for approximately 1 hour
- **Refresh tokens**: Valid for 90 days with activity, 14 days without activity
- The `offline_access` scope is required to receive refresh tokens
- Tokens are automatically refreshed by the application when needed

## Security Best Practices

1. **Client secrets expire** - Set calendar reminders before expiration
2. **Use certificates in production** - More secure than client secrets
3. **Encrypt stored tokens** - Never store tokens in plain text
4. **Never expose secrets** - Keep secrets server-side only
5. **Principle of least privilege** - Only request permissions you actually need

## Testing Your Setup

1. Start the application:
   ```bash
   docker compose up --build
   ```
2. Navigate to `http://localhost:5173`
3. Click "Login with Microsoft"
4. Sign in with your Microsoft account
5. Accept the permission consent prompt
6. You should be redirected to the dashboard

If you encounter issues, check the Docker logs:
```bash
docker compose logs oauth_backend
```
