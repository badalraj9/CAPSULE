import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import Documents from './pages/Documents';
import Graph from './pages/Graph';

const App = () => {
    return (
        <BrowserRouter>
            <Routes>
                <Route path="/" element={<Layout />}>
                    <Route index element={<Navigate to="/documents" replace />} />
                    <Route path="documents" element={<Documents />} />
                    <Route path="graph" element={<Graph />} />
                    <Route path="*" element={<div className="p-10">Not Found</div>} />
                </Route>
            </Routes>
        </BrowserRouter>
    );
};

export default App;
