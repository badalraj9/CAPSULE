import React from 'react';

const TopBar = ({ title }) => {
    return (
        <div className="h-16 border-b border-capsule-light bg-capsule-dark/95 backdrop-blur flex items-center justify-between px-6 sticky top-0 z-10">
            <h1 className="text-xl font-semibold text-capsule-text">{title}</h1>
            <div className="flex items-center space-x-4">
                <div className="w-8 h-8 rounded-full bg-capsule-light flex items-center justify-center text-xs text-capsule-muted cursor-pointer hover:bg-capsule-accent hover:text-white transition-colors">
                    JS
                </div>
            </div>
        </div>
    );
};

export default TopBar;
