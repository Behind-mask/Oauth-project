/**
 * Dashboard Overview - Modern dashboard with stats and quick actions
 */
import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import AccountManager from '../components/AccountManager';

const DashboardOverview = () => {
    const { user, activeProvider, tokenStatus } = useAuth();

    const formatDate = (dateString) => {
        if (!dateString) return 'N/A';
        return new Date(dateString).toLocaleString();
    };

    const getTimeRemaining = () => {
        if (!tokenStatus?.expires_at) return 'Unknown';
        const expires = new Date(tokenStatus.expires_at);
        const now = new Date();
        const diff = expires - now;

        if (diff < 0) return 'Expired';

        const hours = Math.floor(diff / (1000 * 60 * 60));
        const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));

        if (hours > 0) return `${hours}h ${minutes}m`;
        return `${minutes}m`;
    };

    return (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            {/* Welcome Header */}
            <div>
                <h2 style={{
                    fontSize: '1.75rem',
                    fontWeight: 600,
                    marginBottom: '0.5rem',
                    background: 'linear-gradient(135deg, var(--text-primary), var(--accent-secondary))',
                    WebkitBackgroundClip: 'text',
                    backgroundClip: 'text',
                    color: 'transparent'
                }}>
                    Welcome back, {user?.name?.split(' ')[0] || 'User'}! 👋
                </h2>
                <p style={{ color: 'var(--text-secondary)' }}>
                    Here's an overview of your email accounts
                </p>
            </div>

            {/* Stats Cards */}
            <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
                gap: '1rem'
            }}>
                {/* Token Status Card */}
                <div className="card" style={{
                    background: tokenStatus?.is_expired
                        ? 'linear-gradient(135deg, rgba(239, 68, 68, 0.1), rgba(220, 38, 38, 0.05))'
                        : 'linear-gradient(135deg, rgba(16, 185, 129, 0.1), rgba(5, 150, 105, 0.05))',
                    borderColor: tokenStatus?.is_expired ? 'rgba(239, 68, 68, 0.3)' : 'rgba(16, 185, 129, 0.3)'
                }}>
                    <div style={{
                        fontSize: '0.75rem',
                        fontWeight: 600,
                        textTransform: 'uppercase',
                        letterSpacing: '0.05em',
                        color: 'var(--text-muted)',
                        marginBottom: '0.5rem'
                    }}>
                        Token Status
                    </div>
                    <div style={{
                        fontSize: '1.5rem',
                        fontWeight: 700,
                        color: tokenStatus?.is_expired ? 'var(--danger)' : 'var(--success)'
                    }}>
                        {tokenStatus?.is_expired ? 'Expired' : 'Active'}
                    </div>
                    <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
                        {tokenStatus?.is_expired ? 'Please reconnect' : `Expires in ${getTimeRemaining()}`}
                    </div>
                </div>

                {/* Provider Card */}
                <div className="card">
                    <div style={{
                        fontSize: '0.75rem',
                        fontWeight: 600,
                        textTransform: 'uppercase',
                        letterSpacing: '0.05em',
                        color: 'var(--text-muted)',
                        marginBottom: '0.5rem'
                    }}>
                        Active Provider
                    </div>
                    <div style={{
                        fontSize: '1.5rem',
                        fontWeight: 700,
                        textTransform: 'capitalize',
                        color: 'var(--text-primary)'
                    }}>
                        {activeProvider || 'None'}
                    </div>
                    <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
                        {user?.email || 'No email connected'}
                    </div>
                </div>

                {/* Quick Action Card */}
                <div className="card" style={{
                    background: 'linear-gradient(135deg, rgba(124, 58, 237, 0.1), rgba(6, 182, 212, 0.05))',
                    borderColor: 'rgba(124, 58, 237, 0.3)'
                }}>
                    <div style={{
                        fontSize: '0.75rem',
                        fontWeight: 600,
                        textTransform: 'uppercase',
                        letterSpacing: '0.05em',
                        color: 'var(--text-muted)',
                        marginBottom: '0.5rem'
                    }}>
                        Quick Action
                    </div>
                    <Link
                        to="/dashboard/compose"
                        style={{
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '0.5rem',
                            fontSize: '1.25rem',
                            fontWeight: 600,
                            color: 'var(--accent-primary)',
                            textDecoration: 'none'
                        }}
                    >
                        ✉️ Compose New
                    </Link>
                    <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
                        Send a new email
                    </div>
                </div>
            </div>

            {/* Connected Accounts Manager */}
            <AccountManager />

            {/* Quick Actions */}
            <div className="card">
                <h3 style={{ marginBottom: '1rem', fontWeight: 600 }}>Quick Actions</h3>
                <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
                    <Link
                        to="/dashboard/inbox"
                        className="btn-primary"
                        style={{ textDecoration: 'none', display: 'inline-flex', alignItems: 'center', gap: '0.5rem' }}
                    >
                        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <polyline points="22 12 16 12 14 15 10 15 8 12 2 12"></polyline>
                            <path d="M5.45 5.11L2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"></path>
                        </svg>
                        View Inbox
                    </Link>
                    <Link
                        to="/dashboard/compose"
                        className="btn-secondary"
                        style={{ textDecoration: 'none', display: 'inline-flex', alignItems: 'center', gap: '0.5rem' }}
                    >
                        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
                            <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
                        </svg>
                        Compose Email
                    </Link>
                </div>
            </div>
        </div>
    );
};

export default DashboardOverview;
