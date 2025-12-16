/**
 * Aurora Background - Optimized animated aurora effect
 * Uses CSS-based animation instead of canvas for better performance
 */
import React from 'react';
import './Aurora.css';

const Aurora = ({
    colorStops = ["#7c3aed", "#06b6d4", "#3b82f6"],
    speed = 8  // Animation duration in seconds
}) => {
    return (
        <div className="aurora-container" aria-hidden="true">
            {/* Animated gradient blobs */}
            <div
                className="aurora-blob aurora-blob-1"
                style={{
                    background: `radial-gradient(circle, ${colorStops[0]}40 0%, transparent 70%)`,
                    animationDuration: `${speed}s`
                }}
            />
            <div
                className="aurora-blob aurora-blob-2"
                style={{
                    background: `radial-gradient(circle, ${colorStops[1]}40 0%, transparent 70%)`,
                    animationDuration: `${speed * 1.2}s`
                }}
            />
            <div
                className="aurora-blob aurora-blob-3"
                style={{
                    background: `radial-gradient(circle, ${colorStops[2]}40 0%, transparent 70%)`,
                    animationDuration: `${speed * 0.8}s`
                }}
            />

            {/* Static noise texture overlay */}
            <div className="aurora-noise" />
        </div>
    );
};

export default Aurora;
