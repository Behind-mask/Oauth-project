/**
 * Inbox Page - Modern email list with glassmorphism styling
 */
import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { emailService } from '../services/api';

const InboxPage = () => {
    const { user, activeAccount, activeProvider } = useAuth();
    const [emails, setEmails] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [page, setPage] = useState(1);
    const [totalPages, setTotalPages] = useState(1);
    const pageSize = 20;

    // Refetch emails when active account changes
    useEffect(() => {
        if (user?.id && activeAccount) {
            setEmails([]); // Clear current emails immediately
            setPage(1);
            fetchEmails(1); // Pass page directly to avoid stale state
        }
    }, [user?.id, activeAccount]); // Watch activeAccount (email) not just provider

    const fetchEmails = async (pageNum = page) => {
        try {
            setLoading(true);
            setError(null);
            const data = await emailService.getInbox(user.id, pageNum, pageSize);
            setEmails(data.messages || []);
            setTotalPages(Math.ceil((data.total || 1) / pageSize));
        } catch (err) {
            console.error('Failed to fetch emails:', err);
            setError('Failed to load inbox. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const formatDate = (dateString) => {
        if (!dateString) return '';
        const date = new Date(dateString);
        const now = new Date();
        const isToday = date.toDateString() === now.toDateString();

        if (isToday) {
            return date.toLocaleTimeString('en-US', {
                hour: '2-digit',
                minute: '2-digit'
            });
        }

        return date.toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric'
        });
    };

    const getInitials = (sender) => {
        if (!sender) return '?';
        const name = sender.split('<')[0].trim();
        const parts = name.split(' ');
        if (parts.length >= 2) {
            return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
        }
        return name.substring(0, 2).toUpperCase();
    };

    const getSenderName = (sender) => {
        if (!sender) return 'Unknown';
        const match = sender.match(/^([^<]+)/);
        return match ? match[1].trim() : sender;
    };

    // Loading skeleton
    if (loading) {
        return (
            <div className="inbox">
                <div className="inbox-header">
                    <h3>Inbox</h3>
                </div>
                <div className="email-list">
                    {[1, 2, 3, 4, 5].map((i) => (
                        <div key={i} className="email-item" style={{ opacity: 0.6 }}>
                            <div className="skeleton" style={{ width: 40, height: 40, borderRadius: '50%' }}></div>
                            <div className="email-content" style={{ flex: 1 }}>
                                <div className="skeleton" style={{ width: '30%', height: 16, marginBottom: 8 }}></div>
                                <div className="skeleton" style={{ width: '80%', height: 14 }}></div>
                            </div>
                            <div className="skeleton" style={{ width: 60, height: 14 }}></div>
                        </div>
                    ))}
                </div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="inbox">
                <div className="error" style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                    <span>{error}</span>
                    <button className="btn-secondary" onClick={fetchEmails}>
                        Retry
                    </button>
                </div>
            </div>
        );
    }

    return (
        <div className="inbox">
            <div className="inbox-header">
                <h3>Inbox</h3>
                <button className="btn-secondary" onClick={fetchEmails}>
                    <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" style={{ marginRight: 6 }}>
                        <polyline points="23 4 23 10 17 10"></polyline>
                        <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"></path>
                    </svg>
                    Refresh
                </button>
            </div>

            {emails.length === 0 ? (
                <div className="card" style={{ textAlign: 'center', padding: '4rem 2rem' }}>
                    <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>📭</div>
                    <h3 style={{ marginBottom: '0.5rem', color: 'var(--text-primary)' }}>No emails found</h3>
                    <p style={{ color: 'var(--text-muted)' }}>Your inbox is empty or no messages match your filters.</p>
                </div>
            ) : (
                <>
                    <div className="email-list">
                        {emails.map((email, index) => (
                            <Link
                                key={email.id}
                                to={`/dashboard/email/${email.id}`}
                                className="email-item"
                                style={{
                                    textDecoration: 'none',
                                    color: 'inherit',
                                    animationDelay: `${index * 50}ms`,
                                    animation: 'fadeInUp 0.4s ease-out forwards',
                                    opacity: 0
                                }}
                            >
                                {/* Avatar */}
                                <div style={{
                                    width: 40,
                                    height: 40,
                                    borderRadius: '50%',
                                    background: 'linear-gradient(135deg, var(--accent-primary), var(--accent-secondary))',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    fontSize: '0.75rem',
                                    fontWeight: 600,
                                    color: 'white',
                                    flexShrink: 0
                                }}>
                                    {getInitials(email.from || email.sender)}
                                </div>

                                <div className="email-content">
                                    <div className="sender">
                                        {getSenderName(email.from || email.sender)}
                                    </div>
                                    <div className="subject">
                                        {email.subject || '(No Subject)'}
                                    </div>
                                    <div className="snippet">
                                        {email.snippet || email.bodyPreview || ''}
                                    </div>
                                </div>

                                <div className="date">
                                    {formatDate(email.date || email.receivedDateTime)}
                                </div>
                            </Link>
                        ))}
                    </div>

                    <div className="pagination">
                        <button
                            className="btn-secondary"
                            onClick={() => setPage(p => Math.max(1, p - 1))}
                            disabled={page <= 1}
                        >
                            ← Previous
                        </button>
                        <span>
                            Page {page} of {totalPages}
                        </span>
                        <button
                            className="btn-secondary"
                            onClick={() => setPage(p => p + 1)}
                            disabled={page >= totalPages}
                        >
                            Next →
                        </button>
                    </div>
                </>
            )}
        </div>
    );
};

export default InboxPage;
