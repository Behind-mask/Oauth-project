/**
 * Account Manager Component - Multi-account support with Add Account always visible
 */
import React, { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';

const AccountManager = () => {
    const { accounts, activeAccount, switchAccount, disconnectAccount, login } = useAuth();
    const [showAddAccount, setShowAddAccount] = useState(false);

    const getProviderStyle = (provider) => {
        const styles = {
            google: { bg: '#4285f4', gradient: 'linear-gradient(135deg, #4285f4, #3367d6)', label: 'Google', icon: '🔴' },
            microsoft: { bg: '#00a4ef', gradient: 'linear-gradient(135deg, #00a4ef, #0078d4)', label: 'Microsoft', icon: '🔷' },
            zoho: { bg: '#e42527', gradient: 'linear-gradient(135deg, #e42527, #c71e20)', label: 'Zoho', icon: '🟠' },
        };
        return styles[provider] || { bg: '#64748b', gradient: '#64748b', label: provider, icon: '📧' };
    };

    // Group accounts by provider for display
    const groupedAccounts = accounts.reduce((acc, account) => {
        if (!acc[account.provider]) {
            acc[account.provider] = [];
        }
        acc[account.provider].push(account);
        return acc;
    }, {});

    // All providers are always available for adding more accounts
    const allProviders = ['google', 'microsoft', 'zoho'];

    return (
        <div className="card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
                <h3 style={{ fontWeight: 600 }}>Connected Accounts</h3>
                {/* Always show Add Account button */}
                <button
                    className="btn-secondary"
                    onClick={() => setShowAddAccount(!showAddAccount)}
                    style={{ padding: '0.5rem 1rem', display: 'inline-flex', alignItems: 'center', gap: '0.5rem' }}
                >
                    {showAddAccount ? '✕ Cancel' : '+ Add Account'}
                </button>
            </div>

            {/* Add Account Panel */}
            {showAddAccount && (
                <div style={{
                    padding: '1.25rem',
                    background: 'var(--bg-secondary)',
                    borderRadius: 'var(--radius-md)',
                    marginBottom: '1rem',
                    border: '1px solid var(--border-primary)'
                }}>
                    <p style={{ marginBottom: '1rem', color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
                        Connect an email account (you can add multiple accounts per provider):
                    </p>
                    <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
                        {allProviders.map(provider => {
                            const style = getProviderStyle(provider);
                            const count = groupedAccounts[provider]?.length || 0;
                            return (
                                <button
                                    key={provider}
                                    onClick={() => login(provider)}
                                    style={{
                                        background: style.gradient,
                                        color: 'white',
                                        padding: '0.625rem 1.25rem',
                                        borderRadius: 'var(--radius-md)',
                                        border: 'none',
                                        cursor: 'pointer',
                                        fontWeight: 500,
                                        fontSize: '0.875rem',
                                        transition: 'all 0.2s ease',
                                        boxShadow: 'var(--shadow-sm)',
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: '0.5rem'
                                    }}
                                    onMouseEnter={(e) => {
                                        e.target.style.transform = 'translateY(-2px)';
                                        e.target.style.boxShadow = `0 8px 20px ${style.bg}40`;
                                    }}
                                    onMouseLeave={(e) => {
                                        e.target.style.transform = 'translateY(0)';
                                        e.target.style.boxShadow = 'var(--shadow-sm)';
                                    }}
                                >
                                    Add {style.label}
                                    {count > 0 && (
                                        <span style={{
                                            background: 'rgba(255,255,255,0.2)',
                                            padding: '0.125rem 0.5rem',
                                            borderRadius: '999px',
                                            fontSize: '0.75rem'
                                        }}>
                                            {count} connected
                                        </span>
                                    )}
                                </button>
                            );
                        })}
                    </div>
                </div>
            )}

            {/* Connected Accounts List - Grouped by Provider */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                {Object.entries(groupedAccounts).map(([provider, providerAccounts]) => {
                    const style = getProviderStyle(provider);

                    return (
                        <div key={provider}>
                            {/* Provider Header */}
                            <div style={{
                                display: 'flex',
                                alignItems: 'center',
                                gap: '0.5rem',
                                marginBottom: '0.5rem',
                                paddingLeft: '0.25rem'
                            }}>
                                <span style={{
                                    display: 'inline-flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    padding: '0.25rem 0.5rem',
                                    borderRadius: 'var(--radius-sm)',
                                    background: style.gradient,
                                    color: 'white',
                                    fontSize: '0.7rem',
                                    fontWeight: 600,
                                    letterSpacing: '0.02em'
                                }}>
                                    {style.label}
                                </span>
                                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                                    {providerAccounts.length} account{providerAccounts.length > 1 ? 's' : ''}
                                </span>
                            </div>

                            {/* Provider Accounts */}
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.375rem' }}>
                                {providerAccounts.map((account) => {
                                    const isActive = account.email === activeAccount;

                                    return (
                                        <div
                                            key={account.email}
                                            style={{
                                                display: 'flex',
                                                alignItems: 'center',
                                                justifyContent: 'space-between',
                                                padding: '0.75rem 1rem',
                                                background: isActive ? 'var(--bg-glass-hover)' : 'var(--bg-glass)',
                                                borderRadius: 'var(--radius-md)',
                                                border: isActive ? '1px solid var(--accent-primary)' : '1px solid var(--border-glass)',
                                                cursor: 'pointer',
                                                transition: 'all 0.2s ease'
                                            }}
                                            onClick={() => switchAccount(account.email)}
                                            onMouseEnter={(e) => {
                                                if (!isActive) {
                                                    e.currentTarget.style.borderColor = 'var(--border-glass-hover)';
                                                    e.currentTarget.style.background = 'var(--bg-glass-hover)';
                                                }
                                            }}
                                            onMouseLeave={(e) => {
                                                if (!isActive) {
                                                    e.currentTarget.style.borderColor = 'var(--border-glass)';
                                                    e.currentTarget.style.background = 'var(--bg-glass)';
                                                }
                                            }}
                                        >
                                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                                                {/* Email */}
                                                <span style={{
                                                    color: 'var(--text-primary)',
                                                    fontWeight: 500,
                                                    fontSize: '0.875rem'
                                                }}>
                                                    {account.email}
                                                </span>

                                                {/* Active Badge */}
                                                {isActive && (
                                                    <span style={{
                                                        fontSize: '0.7rem',
                                                        color: 'var(--accent-primary)',
                                                        fontWeight: 600,
                                                        background: 'rgba(124, 58, 237, 0.1)',
                                                        padding: '0.2rem 0.5rem',
                                                        borderRadius: 'var(--radius-sm)'
                                                    }}>
                                                        Active
                                                    </span>
                                                )}
                                            </div>

                                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                                                {/* Status Indicator */}
                                                <span style={{
                                                    width: '8px',
                                                    height: '8px',
                                                    borderRadius: '50%',
                                                    background: account.is_expired ? 'var(--danger)' : 'var(--success)',
                                                    boxShadow: account.is_expired
                                                        ? '0 0 8px rgba(239, 68, 68, 0.5)'
                                                        : '0 0 8px rgba(16, 185, 129, 0.5)'
                                                }}></span>

                                                {/* Disconnect Button */}
                                                <button
                                                    onClick={(e) => {
                                                        e.stopPropagation();
                                                        if (confirm(`Disconnect ${account.email}?`)) {
                                                            disconnectAccount(account.email);
                                                        }
                                                    }}
                                                    className="btn-ghost"
                                                    style={{
                                                        color: 'var(--text-muted)',
                                                        padding: '0.25rem 0.5rem',
                                                        fontSize: '0.75rem'
                                                    }}
                                                >
                                                    Disconnect
                                                </button>
                                            </div>
                                        </div>
                                    );
                                })}
                            </div>
                        </div>
                    );
                })}
            </div>

            {accounts.length === 0 && (
                <div style={{
                    textAlign: 'center',
                    padding: '2rem',
                    color: 'var(--text-muted)'
                }}>
                    <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>🔗</div>
                    <p>No accounts connected</p>
                    <p style={{ fontSize: '0.875rem', marginTop: '0.5rem' }}>
                        Click "Add Account" above to connect your email accounts
                    </p>
                </div>
            )}
        </div>
    );
};

export default AccountManager;
