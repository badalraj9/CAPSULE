import React from 'react';
import { NavLink } from 'react-router-dom';
import { BookOpen, Share2, FileText, Settings, Search } from 'lucide-react';

const Sidebar = () => {
    return (
        <div className="w-64 h-screen bg-capsule-dark border-r border-capsule-light flex flex-col">
            <div className="p-4 border-b border-capsule-light flex items-center space-x-2">
                <div className="w-8 h-8 bg-capsule-accent rounded-lg flex items-center justify-center font-bold text-white">
                    C
                </div>
                <span className="font-bold text-lg tracking-wide text-white">CAPSULE</span>
            </div>

            <div className="p-4">
                <div className="relative">
                    <Search className="w-4 h-4 absolute left-3 top-3 text-capsule-muted" />
                    <input
                        type="text"
                        placeholder="Search..."
                        className="w-full bg-capsule-light text-sm text-capsule-text rounded-md pl-10 pr-4 py-2 focus:outline-none focus:ring-1 focus:ring-capsule-accent"
                    />
                </div>
            </div>

            <nav className="flex-1 overflow-y-auto py-2">
                <NavLink
                    to="/documents"
                    className={({ isActive }) =>
                        `flex items-center space-x-3 px-6 py-3 text-sm font-medium transition-colors ${
                            isActive ? 'bg-capsule-light text-capsule-accent border-r-2 border-capsule-accent' : 'text-capsule-muted hover:bg-capsule-light/50 hover:text-capsule-text'
                        }`
                    }
                >
                    <BookOpen className="w-5 h-5" />
                    <span>Documents</span>
                </NavLink>

                <NavLink
                    to="/graph"
                    className={({ isActive }) =>
                        `flex items-center space-x-3 px-6 py-3 text-sm font-medium transition-colors ${
                            isActive ? 'bg-capsule-light text-capsule-accent border-r-2 border-capsule-accent' : 'text-capsule-muted hover:bg-capsule-light/50 hover:text-capsule-text'
                        }`
                    }
                >
                    <Share2 className="w-5 h-5" />
                    <span>Knowledge Graph</span>
                </NavLink>

                <NavLink
                    to="/notes"
                    className={({ isActive }) =>
                        `flex items-center space-x-3 px-6 py-3 text-sm font-medium transition-colors ${
                            isActive ? 'bg-capsule-light text-capsule-accent border-r-2 border-capsule-accent' : 'text-capsule-muted hover:bg-capsule-light/50 hover:text-capsule-text'
                        }`
                    }
                >
                    <FileText className="w-5 h-5" />
                    <span>Notes</span>
                </NavLink>
            </nav>

            <div className="p-4 border-t border-capsule-light">
                <button className="flex items-center space-x-3 px-2 py-2 text-sm font-medium text-capsule-muted hover:text-capsule-text transition-colors w-full">
                    <Settings className="w-5 h-5" />
                    <span>Settings</span>
                </button>
            </div>
        </div>
    );
};

export default Sidebar;
