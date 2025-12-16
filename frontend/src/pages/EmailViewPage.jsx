/**
 * Email View Page - Display email with HTML content and attachments
 */
import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { emailService } from '../services/api';
import DOMPurify from 'dompurify';

const EmailViewPage = () => {
    const { emailId } = useParams();
    const { user } = useAuth();
    const [email, setEmail] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        if (user?.id && emailId) {
            fetchEmail();
        }
    }, [user?.id, emailId]);

    const fetchEmail = async () => {
        try {
            setLoading(true);
            setError(null);
            const data = await emailService.getEmail(user.id, emailId);
            setEmail(data);
        } catch (err) {
            console.error('Failed to fetch email:', err);
            setError('Failed to load email. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const formatDate = (dateString) => {
        if (!dateString) return '';
        const date = new Date(dateString);
        return date.toLocaleString('en-US', {
            weekday: 'long',
            year: 'numeric',
            month: 'long',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    };

    const getHtmlContent = () => {
        if (!email) return '';

        // Get HTML body
        let html = email.body_html || email.body?.content || '';

        // If no HTML, wrap text in basic HTML
        if (!html && email.body_text) {
            html = `<pre style="white-space: pre-wrap; font-family: inherit;">${email.body_text}</pre>`;
        }

        // Sanitize HTML to prevent XSS
        return DOMPurify.sanitize(html, {
            ADD_TAGS: ['style'],
            ADD_ATTR: ['target'],
        });
    };

    const downloadAttachment = (attachment) => {
        const url = emailService.getAttachmentUrl(
            user.id,
            emailId,
            attachment.id,
            attachment.filename || attachment.name
        );
        window.open(url, '_blank');
    };

    if (loading) {
        return (
            <div className="loading">
                <div className="spinner"></div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="error">
                {error}
                <button onClick={fetchEmail} style={{ marginLeft: '1rem' }}>
                    Retry
                </button>
            </div>
        );
    }

    if (!email) {
        return (
            <div className="error">
                Email not found.
                <Link to="/dashboard/inbox" style={{ marginLeft: '1rem' }}>
                    Back to Inbox
                </Link>
            </div>
        );
    }

    const attachments = email.attachments || [];

    return (
        <div className="email-view">
            <div style={{ marginBottom: '1rem' }}>
                <Link to="/dashboard/inbox" className="btn-secondary">
                    ← Back to Inbox
                </Link>
            </div>

            <div className="card">
                <div className="email-header">
                    <h2>{email.subject || '(No Subject)'}</h2>
                    <div className="email-meta">
                        <div>
                            <strong>From:</strong> {email.from || 'Unknown'}
                        </div>
                        <div>
                            <strong>To:</strong> {Array.isArray(email.to) ? email.to.join(', ') : email.to}
                        </div>
                        {email.cc?.length > 0 && (
                            <div>
                                <strong>CC:</strong> {Array.isArray(email.cc) ? email.cc.join(', ') : email.cc}
                            </div>
                        )}
                        <div>
                            <strong>Date:</strong> {formatDate(email.date)}
                        </div>
                    </div>
                </div>

                <div
                    className="email-body"
                    dangerouslySetInnerHTML={{ __html: getHtmlContent() }}
                />

                {attachments.length > 0 && (
                    <div className="attachments">
                        <h3>Attachments ({attachments.length})</h3>
                        <div className="attachment-list">
                            {attachments.map((attachment, index) => (
                                <button
                                    key={attachment.id || index}
                                    className="attachment-item"
                                    onClick={() => downloadAttachment(attachment)}
                                    title="Click to download"
                                >
                                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                                        <polyline points="7 10 12 15 17 10" />
                                        <line x1="12" y1="15" x2="12" y2="3" />
                                    </svg>
                                    {attachment.filename || attachment.name || 'Attachment'}
                                    {attachment.size && (
                                        <span style={{ color: 'var(--text-secondary)', fontSize: '0.75rem' }}>
                                            ({Math.round(attachment.size / 1024)} KB)
                                        </span>
                                    )}
                                </button>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default EmailViewPage;
