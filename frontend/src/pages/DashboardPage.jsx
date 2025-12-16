/**
 * Dashboard Page - Modern sidebar with multi-account switcher
 */
import React, { useState } from 'react';
import { Link, Outlet, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

// Icons as SVG components
const InboxIcon = () => (
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <polyline points="22 12 16 12 14 15 10 15 8 12 2 12"></polyline>
        <path d="M5.45 5.11L2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"></path>
    </svg>
);

const ComposeIcon = () => (
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
        <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
    </svg>
);

const HomeIcon = () => (
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path>
        <polyline points="9 22 9 12 15 12 15 22"></polyline>
    </svg>
);

const LogoutIcon = () => (
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path>
        <polyline points="16 17 21 12 16 7"></polyline>
        <line x1="21" y1="12" x2="9" y2="12"></line>
    </svg>
);

const PlusIcon = () => (
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <line x1="12" y1="5" x2="12" y2="19"></line>
        <line x1="5" y1="12" x2="19" y2="12"></line>
    </svg>
);

const DashboardPage = () => {
    const { user, accounts, activeAccount, activeProvider, tokenStatus, logout, login, switchAccount, loading } = useAuth();
    const location = useLocation();
    const [showAccountMenu, setShowAccountMenu] = useState(false);

    if (loading) {
        return (
            <div className="loading" style={{ minHeight: '100vh' }}>
                <div className="spinner"></div>
            </div>
        );
    }

    const getProviderInfo = (provider) => {
        const providers = {
            google: { color: '#4285f4', label: 'Google' },
            microsoft: { color: '#00a4ef', label: 'Microsoft' },
            zoho: { color: '#e42527', label: 'Zoho' },
        };
        return providers[provider] || { color: '#64748b', label: provider };
    };

    const providerInfo = getProviderInfo(activeProvider);

    const isActive = (path) => {
        if (path === '/dashboard' && location.pathname === '/dashboard') return true;
        if (path !== '/dashboard' && location.pathname.startsWith(path)) return true;
        return false;
    };

    const getInitials = (email) => {
        if (!email) return '?';
        return email[0].toUpperCase();
    };

    return (
        <div className="dashboard-layout">
            {/* Sidebar */}
            <aside className="sidebar">
                {/* Navigation Section */}
                <div className="sidebar-section">
                    <span className="sidebar-title">Navigation</span>

                    <Link
                        to="/dashboard"
                        className={`sidebar-link ${location.pathname === '/dashboard' ? 'active' : ''}`}
                    >
                        <HomeIcon />
                        Overview
                    </Link>

                    <Link
                        to="/dashboard/inbox"
                        className={`sidebar-link ${isActive('/dashboard/inbox') || isActive('/dashboard/email') ? 'active' : ''}`}
                    >
                        <InboxIcon />
                        Inbox
                    </Link>

                    <Link
                        to="/dashboard/compose"
                        className={`sidebar-link ${isActive('/dashboard/compose') ? 'active' : ''}`}
                    >
                        <ComposeIcon />
                        Compose
                    </Link>
                </div>

                {/* Accounts Section - Multi-account switcher */}
                <div className="sidebar-section">
                    <span className="sidebar-title">Accounts ({accounts.length})</span>

                    {/* Account list */}
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                        {accounts.map((account) => {
                            const info = getProviderInfo(account.provider);
                            const isActiveAcct = account.email === activeAccount;

                            return (
                                <button
                                    key={account.email}
                                    onClick={() => switchAccount(account.email)}
                                    className={`sidebar-link ${isActiveAcct ? 'active' : ''}`}
                                    style={{
                                        width: '100%',
                                        textAlign: 'left',
                                        background: isActiveAcct ? 'var(--bg-glass-hover)' : 'transparent',
                                        border: 'none'
                                    }}
                                >
                                    <span style={{
                                        width: '28px',
                                        height: '28px',
                                        borderRadius: '50%',
                                        background: `linear-gradient(135deg, ${info.color}, ${info.color}99)`,
                                        display: 'flex',
                                        alignItems: 'center',
                                        justifyContent: 'center',
                                        fontSize: '0.7rem',
                                        fontWeight: '600',
                                        color: 'white',
                                        flexShrink: 0
                                    }}>
                                        {getInitials(account.email)}
                                    </span>
                                    <div style={{ flex: 1, minWidth: 0 }}>
                                        <div style={{
                                            fontSize: '0.75rem',
                                            fontWeight: isActiveAcct ? 600 : 400,
                                            whiteSpace: 'nowrap',
                                            overflow: 'hidden',
                                            textOverflow: 'ellipsis',
                                            color: isActiveAcct ? 'var(--accent-primary)' : 'var(--text-primary)'
                                        }}>
                                            {account.email}
                                        </div>
                                        <div style={{
                                            fontSize: '0.65rem',
                                            color: 'var(--text-muted)',
                                            display: 'flex',
                                            alignItems: 'center',
                                            gap: '0.25rem'
                                        }}>
                                            <span style={{
                                                width: '6px',
                                                height: '6px',
                                                borderRadius: '50%',
                                                background: account.is_expired ? 'var(--danger)' : 'var(--success)'
                                            }}></span>
                                            {info.label}
                                        </div>
                                    </div>
                                </button>
                            );
                        })}

                        {/* Add Account Button */}
                        <div style={{ position: 'relative' }}>
                            <button
                                onClick={() => setShowAccountMenu(!showAccountMenu)}
                                className="sidebar-link"
                                style={{
                                    width: '100%',
                                    textAlign: 'left',
                                    background: 'transparent',
                                    border: '1px dashed var(--border-glass)',
                                    marginTop: '0.5rem'
                                }}
                            >
                                <PlusIcon />
                                <span style={{ fontSize: '0.75rem' }}>Add Account</span>
                            </button>

                            {/* Provider dropdown - appears BELOW the button */}
                            {showAccountMenu && (
                                <div style={{
                                    position: 'absolute',
                                    left: 0,
                                    top: '100%',
                                    marginTop: '0.25rem',
                                    background: 'var(--bg-secondary)',
                                    border: '1px solid var(--border-glass)',
                                    borderRadius: 'var(--radius-md)',
                                    padding: '0.5rem',
                                    zIndex: 1000,
                                    minWidth: '100%',
                                    boxShadow: 'var(--shadow-lg)'
                                }}>
                                    {['google', 'microsoft', 'zoho'].map(provider => {
                                        const info = getProviderInfo(provider);
                                        return (
                                            <button
                                                key={provider}
                                                onClick={() => {
                                                    setShowAccountMenu(false);
                                                    login(provider);
                                                }}
                                                style={{
                                                    display: 'flex',
                                                    alignItems: 'center',
                                                    gap: '0.5rem',
                                                    width: '100%',
                                                    padding: '0.5rem 0.75rem',
                                                    background: 'transparent',
                                                    border: 'none',
                                                    borderRadius: 'var(--radius-sm)',
                                                    color: 'var(--text-primary)',
                                                    cursor: 'pointer',
                                                    fontSize: '0.8rem'
                                                }}
                                                onMouseEnter={(e) => e.target.style.background = 'var(--bg-glass-hover)'}
                                                onMouseLeave={(e) => e.target.style.background = 'transparent'}
                                            >
                                                <span style={{
                                                    width: '8px',
                                                    height: '8px',
                                                    borderRadius: '50%',
                                                    background: info.color
                                                }}></span>
                                                {info.label}
                                            </button>
                                        );
                                    })}
                                </div>
                            )}
                        </div>
                    </div>
                </div>

                {/* Logout Section */}
                <div className="sidebar-section" style={{ marginTop: 'auto' }}>
                    <div className={`token-status ${tokenStatus?.is_expired ? 'expired' : 'active'}`}>
                        <span style={{
                            width: '8px',
                            height: '8px',
                            borderRadius: '50%',
                            background: tokenStatus?.is_expired ? 'var(--danger)' : 'var(--success)'
                        }}></span>
                        {tokenStatus?.status === 'active' ? 'Token Active' : 'Token Expired'}
                    </div>

                    <button
                        className="sidebar-link"
                        onClick={logout}
                        style={{
                            width: '100%',
                            textAlign: 'left',
                            background: 'transparent',
                            border: 'none',
                            color: 'var(--danger)',
                            marginTop: '0.5rem'
                        }}
                    >
                        <LogoutIcon />
                        Logout All
                    </button>
                </div>
            </aside>

            {/* Main Content */}
            <main className="main-content">
                <Outlet />
            </main>
        </div>
    );
};

export default DashboardPage;
