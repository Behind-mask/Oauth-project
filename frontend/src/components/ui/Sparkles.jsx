/**
 * Sparkles - Click sparkle effect wrapper
 * Inspired by React Bits (reactbits.dev)
 */
import React, { useState, useCallback } from 'react';
import './Sparkles.css';

const Sparkle = ({ id, x, y, color, size }) => {
    return (
        <svg
            className="sparkle"
            style={{
                left: x,
                top: y,
                width: size,
                height: size,
            }}
            viewBox="0 0 160 160"
            fill="none"
        >
            <path
                d="M80 0C80 0 84.2846 41.2925 101.496 58.504C118.707 75.7154 160 80 160 80C160 80 118.707 84.2846 101.496 101.496C84.2846 118.707 80 160 80 160C80 160 75.7154 118.707 58.504 101.496C41.2925 84.2846 0 80 0 80C0 80 41.2925 75.7154 58.504 58.504C75.7154 41.2925 80 0 80 0Z"
                fill={color}
            />
        </svg>
    );
};

const Sparkles = ({
    children,
    color = '#FFC700',
    minSize = 10,
    maxSize = 20,
    particleCount = 8
}) => {
    const [sparkles, setSparkles] = useState([]);

    const handleClick = useCallback((e) => {
        const rect = e.currentTarget.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        const newSparkles = [];
        for (let i = 0; i < particleCount; i++) {
            const size = Math.random() * (maxSize - minSize) + minSize;
            const angle = (i / particleCount) * 360;
            const distance = Math.random() * 30 + 20;
            const offsetX = Math.cos((angle * Math.PI) / 180) * distance;
            const offsetY = Math.sin((angle * Math.PI) / 180) * distance;

            newSparkles.push({
                id: Date.now() + i,
                x: x + offsetX,
                y: y + offsetY,
                size,
                color,
            });
        }

        setSparkles((prev) => [...prev, ...newSparkles]);

        // Remove sparkles after animation
        setTimeout(() => {
            setSparkles((prev) =>
                prev.filter((sparkle) => !newSparkles.find((ns) => ns.id === sparkle.id))
            );
        }, 700);
    }, [color, minSize, maxSize, particleCount]);

    return (
        <span className="sparkles-wrapper" onClick={handleClick}>
            {sparkles.map((sparkle) => (
                <Sparkle key={sparkle.id} {...sparkle} />
            ))}
            {children}
        </span>
    );
};

export default Sparkles;
