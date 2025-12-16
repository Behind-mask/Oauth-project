/**
 * Authentication Context Provider - Multi-Account Support (Email-based)
 */
import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { authService } from '../services/api';

const AuthContext = createContext(null);

export const useAuth = () => {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error('useAuth must be used within an AuthProvider');
    }
    return context;
};

export const AuthProvider = ({ children }) => {
    const [user, setUser] = useState(null);
    const [accounts, setAccounts] = useState([]);
    const [activeAccount, setActiveAccount] = useState(null); // Now stores email instead of provider
    const [activeProvider, setActiveProvider] = useState(null); // Still track provider for API calls
    const [tokenStatus, setTokenStatus] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    // Check for user info from URL params (after OAuth callback)
    useEffect(() => {
        const params = new URLSearchParams(window.location.search);
        const userId = params.get('user_id');
        const provider = params.get('provider');
        const errorParam = params.get('error');

        if (errorParam) {
            setError(errorParam);
            setLoading(false);
            window.history.replaceState({}, '', window.location.pathname);
            return;
        }

        if (userId && provider) {
            localStorage.setItem('user_id', userId);
            // Don't set active_account yet - will be set after fetching accounts
            window.history.replaceState({}, '', '/dashboard');
        }

        const storedUserId = localStorage.getItem('user_id');
        if (storedUserId) {
            checkAuthStatus(storedUserId);
        } else {
            setLoading(false);
        }
    }, []);

    const checkAuthStatus = useCallback(async (userId) => {
        try {
            setLoading(true);
            const status = await authService.getStatus(userId);

            if (status.authenticated) {
                setUser(status.user);
                setTokenStatus(status.token_status);

                // Fetch all connected accounts
                const accountsData = await authService.getAccounts(userId);
                setAccounts(accountsData.accounts || []);

                // Set active account from localStorage or first account
                const storedAccount = localStorage.getItem('active_account');
                if (storedAccount && accountsData.accounts.some(a => a.email === storedAccount)) {
                    setActiveAccount(storedAccount);
                    // Find provider for this account
                    const account = accountsData.accounts.find(a => a.email === storedAccount);
                    if (account) {
                        setActiveProvider(account.provider);
                    }
                } else if (accountsData.accounts.length > 0) {
                    // Default to first account
                    const firstAccount = accountsData.accounts[0];
                    setActiveAccount(firstAccount.email);
                    setActiveProvider(firstAccount.provider);
                    localStorage.setItem('active_account', firstAccount.email);
                }
            } else {
                localStorage.removeItem('user_id');
                localStorage.removeItem('active_account');
                setUser(null);
                setAccounts([]);
                setTokenStatus(null);
            }
        } catch (err) {
            console.error('Auth check failed:', err);
            setError('Failed to check authentication status');
        } finally {
            setLoading(false);
        }
    }, []);

    const login = (provider) => {
        // Login flow - pass user.id if logged in (multi-account linking)
        const userId = user?.id || null;
        window.location.href = authService.getLoginUrl(provider, userId);
    };

    const switchAccount = (email) => {
        // Find the account by email
        const account = accounts.find(a => a.email === email);
        if (account) {
            setActiveAccount(email);
            setActiveProvider(account.provider);
            localStorage.setItem('active_account', email);
            setTokenStatus({
                provider: account.provider,
                expires_at: account.expires_at,
                is_expired: account.is_expired,
                status: account.status
            });
        }
    };

    // Legacy support - allow switching by provider (uses first account for that provider)
    const switchProvider = (provider) => {
        const account = accounts.find(a => a.provider === provider);
        if (account) {
            switchAccount(account.email);
        }
    };

    const disconnectAccount = async (email) => {
        if (!user) return;

        try {
            // Use email-based logout
            await authService.logout(user.id, email, true);

            // Refresh accounts
            const accountsData = await authService.getAccounts(user.id);
            setAccounts(accountsData.accounts || []);

            // If we disconnected the active account, switch to another
            if (email === activeAccount && accountsData.accounts.length > 0) {
                switchAccount(accountsData.accounts[0].email);
            }

            // If no accounts left, fully logout
            if (accountsData.accounts.length === 0) {
                localStorage.removeItem('user_id');
                localStorage.removeItem('active_account');
                setUser(null);
                setAccounts([]);
                setTokenStatus(null);
                setActiveAccount(null);
                setActiveProvider(null);
            }
        } catch (err) {
            console.error('Disconnect failed:', err);
            setError('Failed to disconnect account');
        }
    };

    const logout = async () => {
        if (!user) return;

        try {
            setLoading(true);
            // Disconnect all accounts
            for (const account of accounts) {
                try {
                    await authService.logout(user.id, account.email, true);
                } catch (e) {
                    console.error(`Failed to logout ${account.email}:`, e);
                }
            }

            localStorage.removeItem('user_id');
            localStorage.removeItem('active_account');
            setUser(null);
            setAccounts([]);
            setTokenStatus(null);
            setActiveAccount(null);
            setActiveProvider(null);
        } catch (err) {
            console.error('Logout failed:', err);
            setError('Failed to logout');
        } finally {
            setLoading(false);
        }
    };

    const refreshStatus = useCallback(async () => {
        if (user?.id) {
            await checkAuthStatus(user.id);
        }
    }, [user?.id, checkAuthStatus]);

    const value = {
        user,
        accounts,
        activeAccount,      // Email of active account
        activeProvider,     // Provider of active account
        tokenStatus,
        loading,
        error,
        login,
        logout,
        switchAccount,      // Switch by email (preferred)
        switchProvider,     // Switch by provider (legacy)
        disconnectAccount,  // Disconnect by email
        refreshStatus,
        clearError: () => setError(null),
    };

    return (
        <AuthContext.Provider value={value}>
            {children}
        </AuthContext.Provider>
    );
};

export default AuthContext;
