/**
 * Dashboard Page - Modern sidebar layout with navigation
 */
import React from 'react';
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

const DashboardPage = () => {
    const { user, activeAccount, activeProvider, tokenStatus, logout, loading } = useAuth();
    const location = useLocation();

    if (loading) {
        return (
            <div className="loading" style={{ minHeight: '100vh' }}>
                <div className="spinner"></div>
            </div>
        );
    }

    const getProviderInfo = (provider) => {
        const providers = {
            google: { color: '#4285f4', label: 'Google', icon: '🔴' },
            microsoft: { color: '#00a4ef', label: 'Microsoft', icon: '🔷' },
            zoho: { color: '#e42527', label: 'Zoho', icon: '🟠' },
        };
        return providers[provider] || { color: '#64748b', label: provider, icon: '📧' };
    };

    const providerInfo = getProviderInfo(activeProvider);

    const isActive = (path) => {
        if (path === '/dashboard' && location.pathname === '/dashboard') return true;
        if (path !== '/dashboard' && location.pathname.startsWith(path)) return true;
        return false;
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

                {/* Account Section */}
                <div className="sidebar-section">
                    <span className="sidebar-title">Connected Account</span>

                    <div className="sidebar-link" style={{ cursor: 'default' }}>
                        <span style={{
                            width: '32px',
                            height: '32px',
                            borderRadius: '50%',
                            background: `linear-gradient(135deg, ${providerInfo.color}, ${providerInfo.color}99)`,
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            fontSize: '0.875rem',
                            fontWeight: '600',
                            color: 'white'
                        }}>
                            {user?.name?.[0]?.toUpperCase() || user?.email?.[0]?.toUpperCase() || '?'}
                        </span>
                        <div style={{ flex: 1, minWidth: 0 }}>
                            <div style={{
                                fontSize: '0.875rem',
                                fontWeight: 500,
                                whiteSpace: 'nowrap',
                                overflow: 'hidden',
                                textOverflow: 'ellipsis'
                            }}>
                                {user?.name || 'User'}
                            </div>
                            <div style={{
                                fontSize: '0.75rem',
                                color: 'var(--text-muted)',
                                whiteSpace: 'nowrap',
                                overflow: 'hidden',
                                textOverflow: 'ellipsis'
                            }}>
                                {activeAccount || user?.email || providerInfo.label}
                            </div>
                        </div>
                    </div>
                </div>

                {/* Token Status */}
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
                        Logout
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
