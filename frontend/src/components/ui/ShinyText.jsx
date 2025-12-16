/**
 * ShinyText - Animated shimmering text effect
 * Inspired by React Bits (reactbits.dev)
 */
import React from 'react';
import './ShinyText.css';

const ShinyText = ({
    children,
    className = '',
    speed = 3,
    disabled = false
}) => {
    return (
        <span
            className={`shiny-text ${disabled ? 'disabled' : ''} ${className}`}
            style={{ '--shine-speed': `${speed}s` }}
        >
            {children}
        </span>
    );
};

export default ShinyText;
