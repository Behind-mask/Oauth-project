/**
 * Compose Page - HTML email composer with attachments (Dark theme compatible)
 */
import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { emailService } from '../services/api';

const ComposePage = () => {
    const { user, accounts, activeAccount, activeProvider } = useAuth();
    const navigate = useNavigate();
    const fileInputRef = useRef(null);

    // Use activeAccount (email) as the selected sending account
    const [selectedAccount, setSelectedAccount] = useState(activeAccount || '');
    const [formData, setFormData] = useState({
        to: '',
        cc: '',
        bcc: '',
        subject: '',
        bodyHtml: '',
    });
    const [attachments, setAttachments] = useState([]);
    const [sending, setSending] = useState(false);
    const [error, setError] = useState(null);
    const [success, setSuccess] = useState(false);

    // Update selected account when activeAccount changes
    React.useEffect(() => {
        if (activeAccount) {
            setSelectedAccount(activeAccount);
        }
    }, [activeAccount]);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({ ...prev, [name]: value }));
    };

    const handleFileSelect = (e) => {
        const files = Array.from(e.target.files);
        setAttachments(prev => [...prev, ...files]);
    };

    const removeAttachment = (index) => {
        setAttachments(prev => prev.filter((_, i) => i !== index));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();

        if (!formData.to.trim()) {
            setError('Please enter at least one recipient');
            return;
        }

        if (!selectedProvider) {
            setError('Please select a sender account');
            return;
        }

        try {
            setSending(true);
            setError(null);

            await emailService.sendEmail(user.id, formData, attachments);

            setSuccess(true);
            setTimeout(() => {
                navigate('/dashboard/inbox');
            }, 2000);
        } catch (err) {
            console.error('Failed to send email:', err);
            setError('Failed to send email. Please try again.');
        } finally {
            setSending(false);
        }
    };

    const getProviderLabel = (provider) => {
        const labels = { google: 'Google', microsoft: 'Microsoft', zoho: 'Zoho' };
        return labels[provider] || provider;
    };

    if (success) {
        return (
            <div className="compose">
                <div className="success" style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.75rem',
                    fontSize: '1rem'
                }}>
                    <span style={{ fontSize: '1.5rem' }}>✅</span>
                    Email sent successfully! Redirecting to inbox...
                </div>
            </div>
        );
    }

    return (
        <div className="compose">
            <h3 style={{ marginBottom: '1.5rem', fontWeight: 600 }}>✉️ Compose Email</h3>

            {error && (
                <div className="error" style={{ marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
                    <span>{error}</span>
                    <button className="btn-ghost" onClick={() => setError(null)}>
                        Dismiss
                    </button>
                </div>
            )}

            <form onSubmit={handleSubmit} className="compose-form card">
                {/* Sender Account Selection */}
                <div className="form-group">
                    <label htmlFor="sender">Send From</label>
                    <select
                        id="sender"
                        value={selectedAccount}
                        onChange={(e) => setSelectedAccount(e.target.value)}
                        style={{
                            padding: '0.875rem 1rem',
                            background: 'var(--bg-glass)',
                            border: '1px solid var(--border-glass)',
                            borderRadius: 'var(--radius-md)',
                            fontSize: '1rem',
                            fontFamily: 'inherit',
                            color: 'var(--text-primary)',
                            cursor: 'pointer'
                        }}
                    >
                        {accounts.map(account => (
                            <option
                                key={account.email}
                                value={account.email}
                                style={{
                                    background: 'var(--bg-secondary)',
                                    color: 'var(--text-primary)'
                                }}
                            >
                                {getProviderLabel(account.provider)} - {account.email}
                            </option>
                        ))}
                    </select>
                </div>

                <div className="form-group">
                    <label htmlFor="to">To *</label>
                    <input
                        type="text"
                        id="to"
                        name="to"
                        value={formData.to}
                        onChange={handleChange}
                        placeholder="recipient@example.com (comma separated for multiple)"
                        required
                    />
                </div>

                <div className="form-group">
                    <label htmlFor="cc">CC</label>
                    <input
                        type="text"
                        id="cc"
                        name="cc"
                        value={formData.cc}
                        onChange={handleChange}
                        placeholder="cc@example.com"
                    />
                </div>

                <div className="form-group">
                    <label htmlFor="bcc">BCC</label>
                    <input
                        type="text"
                        id="bcc"
                        name="bcc"
                        value={formData.bcc}
                        onChange={handleChange}
                        placeholder="bcc@example.com"
                    />
                </div>

                <div className="form-group">
                    <label htmlFor="subject">Subject</label>
                    <input
                        type="text"
                        id="subject"
                        name="subject"
                        value={formData.subject}
                        onChange={handleChange}
                        placeholder="Email subject"
                    />
                </div>

                <div className="form-group">
                    <label htmlFor="bodyHtml">Message (HTML supported)</label>
                    <textarea
                        id="bodyHtml"
                        name="bodyHtml"
                        value={formData.bodyHtml}
                        onChange={handleChange}
                        placeholder="Write your message here... HTML tags are supported."
                        rows={12}
                        style={{ resize: 'vertical' }}
                    />
                    <small style={{ color: 'var(--text-muted)', fontSize: '0.75rem' }}>
                        Tip: You can use HTML tags like &lt;b&gt;, &lt;i&gt;, &lt;a href=""&gt;, &lt;ul&gt;, etc.
                    </small>
                </div>

                <div className="form-group">
                    <label>Attachments</label>
                    <div className="file-input">
                        <button
                            type="button"
                            className="btn-secondary"
                            onClick={() => fileInputRef.current?.click()}
                            style={{ display: 'inline-flex', alignItems: 'center', gap: '0.5rem' }}
                        >
                            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                <path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"></path>
                            </svg>
                            Add Attachments
                        </button>
                        <input
                            ref={fileInputRef}
                            type="file"
                            multiple
                            onChange={handleFileSelect}
                            style={{ display: 'none' }}
                        />
                    </div>

                    {attachments.length > 0 && (
                        <div className="file-list" style={{ marginTop: '0.75rem' }}>
                            {attachments.map((file, index) => (
                                <div key={index} className="file-item">
                                    <span>📎 {file.name}</span>
                                    <span style={{ color: 'var(--text-muted)', fontSize: '0.75rem' }}>
                                        ({Math.round(file.size / 1024)} KB)
                                    </span>
                                    <button
                                        type="button"
                                        onClick={() => removeAttachment(index)}
                                        style={{
                                            background: 'none',
                                            border: 'none',
                                            color: 'var(--danger)',
                                            padding: '0 0.5rem',
                                            cursor: 'pointer',
                                            fontSize: '1.25rem',
                                            lineHeight: 1
                                        }}
                                    >
                                        ×
                                    </button>
                                </div>
                            ))}
                        </div>
                    )}
                </div>

                {/* Form Actions - Fixed visibility */}
                <div className="form-actions" style={{
                    display: 'flex',
                    gap: '1rem',
                    marginTop: '1.5rem',
                    paddingTop: '1.5rem',
                    borderTop: '1px solid var(--border-glass)'
                }}>
                    <button
                        type="submit"
                        className="btn-primary"
                        disabled={sending}
                        style={{
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '0.5rem',
                            padding: '0.875rem 1.5rem',
                            fontSize: '1rem'
                        }}
                    >
                        {sending ? (
                            <>
                                <span className="spinner" style={{ width: 16, height: 16, borderWidth: 2 }}></span>
                                Sending...
                            </>
                        ) : (
                            <>
                                <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                    <line x1="22" y1="2" x2="11" y2="13"></line>
                                    <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                                </svg>
                                Send Email
                            </>
                        )}
                    </button>
                    <button
                        type="button"
                        className="btn-secondary"
                        onClick={() => navigate('/dashboard/inbox')}
                        style={{ padding: '0.875rem 1.5rem' }}
                    >
                        Cancel
                    </button>
                </div>
            </form>
        </div>
    );
};

export default ComposePage;
