/**
 * GlassCard - Glassmorphism card component
 */
import React from 'react';
import './GlassCard.css';

const GlassCard = ({
    children,
    className = '',
    glow = false,
    glowColor = 'var(--accent-primary)',
    ...props
}) => {
    return (
        <div
            className={`glass-card ${glow ? 'glass-card-glow' : ''} ${className}`}
            style={glow ? { '--glow-color': glowColor } : undefined}
            {...props}
        >
            {children}
        </div>
    );
};

export default GlassCard;
