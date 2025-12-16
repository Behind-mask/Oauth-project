/**
 * Login Page - Modern OAuth provider selection with Aurora background
 */
import React from 'react';
import { useAuth } from '../contexts/AuthContext';
import Aurora from '../components/ui/Aurora';
import ShinyText from '../components/ui/ShinyText';
import Sparkles from '../components/ui/Sparkles';

const LoginPage = () => {
    const { login, loading, error, clearError } = useAuth();

    const handleLogin = (provider) => {
        login(provider);
    };

    return (
        <div className="login-page">
            {/* Animated Aurora Background */}
            <Aurora
                colorStops={["#7c3aed", "#06b6d4", "#3b82f6"]}
                amplitude={1.2}
                speed={0.4}
            />

            <div className="card login-card">
                <h2>
                    <ShinyText speed={4}>
                        ✉️ OAuth Email App
                    </ShinyText>
                </h2>
                <p>Sign in with your email provider to continue</p>

                {error && (
                    <div className="error" style={{ marginBottom: '1.5rem' }}>
                        {error}
                        <button
                            onClick={clearError}
                            className="btn-ghost"
                            style={{ marginLeft: '1rem' }}
                        >
                            Dismiss
                        </button>
                    </div>
                )}

                {loading ? (
                    <div className="loading">
                        <div className="spinner"></div>
                    </div>
                ) : (
                    <div className="oauth-buttons">
                        <Sparkles color="#4285f4" particleCount={6}>
                            <button
                                className="oauth-btn google"
                                onClick={() => handleLogin('google')}
                                style={{ width: '100%' }}
                            >
                                <svg viewBox="0 0 24 24" fill="currentColor">
                                    <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" />
                                    <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" />
                                    <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" />
                                    <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" />
                                </svg>
                                Sign in with Google
                            </button>
                        </Sparkles>

                        <Sparkles color="#00a4ef" particleCount={6}>
                            <button
                                className="oauth-btn microsoft"
                                onClick={() => handleLogin('microsoft')}
                                style={{ width: '100%' }}
                            >
                                <svg viewBox="0 0 24 24" fill="currentColor">
                                    <path d="M0 0h11.5v11.5H0zM12.5 0H24v11.5H12.5zM0 12.5h11.5V24H0zM12.5 12.5H24V24H12.5z" />
                                </svg>
                                Sign in with Microsoft
                            </button>
                        </Sparkles>

                        <Sparkles color="#e42527" particleCount={6}>
                            <button
                                className="oauth-btn zoho"
                                onClick={() => handleLogin('zoho')}
                                style={{ width: '100%' }}
                            >
                                <svg viewBox="0 0 24 24" fill="currentColor">
                                    <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 15h-2v-6h2v6zm4 0h-2V7h2v10z" />
                                </svg>
                                Sign in with Zoho
                            </button>
                        </Sparkles>
                    </div>
                )}

                <p style={{
                    marginTop: '2rem',
                    fontSize: '0.75rem',
                    color: 'var(--text-muted)'
                }}>
                    Secure OAuth 2.0 authentication
                </p>
            </div>
        </div>
    );
};

export default LoginPage;
