/**
 * API Service for backend communication
 */
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
    baseURL: API_URL,
    headers: {
        'Content-Type': 'application/json',
    },
    withCredentials: true,
});

// Auth APIs
export const authService = {
    /**
     * Get login URL for OAuth provider
     * @param provider OAuth provider name (google, microsoft, zoho)
     * @param userId Optional user ID for adding account to existing user
     */
    getLoginUrl: (provider, userId = null) => {
        let url = `${API_URL}/auth/login/${provider}`;
        if (userId) {
            url += `?user_id=${userId}`;
        }
        return url;
    },

    /**
     * Logout and revoke tokens
     * @param userId User ID
     * @param providerOrEmail Provider name (legacy) or email address (multi-account)
     * @param isEmail If true, treat second param as email; otherwise as provider
     */
    logout: async (userId, providerOrEmail, isEmail = false) => {
        const payload = { user_id: userId };
        if (isEmail) {
            payload.email = providerOrEmail;
        } else {
            payload.provider = providerOrEmail;
        }
        const response = await api.post('/auth/logout', payload);
        return response.data;
    },

    /**
     * Get authentication status
     */
    getStatus: async (userId) => {
        const response = await api.get('/auth/status', {
            params: { user_id: userId },
        });
        return response.data;
    },

    /**
     * Get all connected accounts
     */
    getAccounts: async (userId) => {
        const response = await api.get('/auth/accounts', {
            params: { user_id: userId },
        });
        return response.data;
    },
};

// Email APIs
export const emailService = {
    /**
     * Get inbox emails
     */
    getInbox: async (userId, page = 1, pageSize = 20) => {
        const response = await api.get('/emails/inbox', {
            params: { user_id: userId, page, page_size: pageSize },
        });
        return response.data;
    },

    /**
     * Get single email details
     */
    getEmail: async (userId, emailId) => {
        const response = await api.get(`/emails/${emailId}`, {
            params: { user_id: userId },
        });
        return response.data;
    },

    /**
     * Download attachment
     */
    getAttachmentUrl: (userId, emailId, attachmentId, filename) => {
        return `${API_URL}/emails/${emailId}/attachments/${attachmentId}?user_id=${userId}&filename=${encodeURIComponent(filename)}`;
    },

    /**
     * Send email with attachments
     */
    sendEmail: async (userId, emailData, attachments = []) => {
        const formData = new FormData();
        formData.append('user_id', userId);
        formData.append('to', emailData.to);
        formData.append('subject', emailData.subject);
        formData.append('body_html', emailData.bodyHtml);

        if (emailData.cc) {
            formData.append('cc', emailData.cc);
        }
        if (emailData.bcc) {
            formData.append('bcc', emailData.bcc);
        }

        attachments.forEach((file) => {
            formData.append('attachments', file);
        });

        const response = await api.post('/emails/send', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return response.data;
    },
};

export default api;
