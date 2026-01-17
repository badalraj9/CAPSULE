import React from 'react';
import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';

const Layout = () => {
    return (
        <div className="flex h-screen bg-capsule-dark text-capsule-text overflow-hidden">
            <Sidebar />
            <main className="flex-1 overflow-auto flex flex-col relative">
                <Outlet />
            </main>
        </div>
    );
};

export default Layout;
