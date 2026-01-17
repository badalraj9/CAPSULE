import React, { useState, useEffect } from 'react';
import TopBar from '../components/TopBar';
import { executeCommand } from '../api';
import { FilePlus, FileText } from 'lucide-react';

const Documents = () => {
    const [documents, setDocuments] = useState([]);
    const [loading, setLoading] = useState(false);
    const [selectedDoc, setSelectedDoc] = useState(null);
    const [pageImage, setPageImage] = useState(null);

    // Mock initial documents for now since list api might not exist
    useEffect(() => {
        setDocuments([
            { id: '1', name: 'research_paper_v1.pdf', size: '2.4 MB', date: '2h ago' },
            { id: '2', name: 'notes_2023.pdf', size: '1.1 MB', date: '1d ago' },
        ]);
    }, []);

    const handleOpenPdf = async (filename) => {
        setLoading(true);
        try {
            // 1. Open File
            await executeCommand({
                action: 'pdf.open.file',
                path: filename // This assumes file exists in execution context or absolute path, for demo we might need a real path
            });

            // 2. Render Page 1
            const result = await executeCommand({
                action: 'pdf.render.page',
                page_number: 0
            });

            if (result.status === 'success' && result.image_data) {
                setPageImage(`data:image/png;base64,${result.image_data}`);
                setSelectedDoc(filename);
            }
        } catch (error) {
            console.error("Failed to open PDF:", error);
            // Fallback for demo if backend fails (e.g. file not found)
            alert(`Could not open ${filename}. Ensure backend has access to this file.`);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="flex flex-col h-full">
            <TopBar title="Library" />

            <div className="flex-1 p-6 overflow-hidden flex space-x-6">
                {/* Document List */}
                <div className={`flex-1 overflow-y-auto ${selectedDoc ? 'max-w-md hidden md:block' : ''}`}>
                    <div className="flex justify-between items-center mb-6">
                        <h2 className="text-sm font-semibold text-capsule-muted uppercase tracking-wider">Recent Files</h2>
                        <button className="flex items-center space-x-2 text-xs bg-capsule-accent hover:bg-blue-600 text-white px-3 py-1.5 rounded-md transition-colors">
                            <FilePlus className="w-4 h-4" />
                            <span>Import</span>
                        </button>
                    </div>

                    <div className="grid grid-cols-1 gap-3">
                        {documents.map((doc) => (
                            <div
                                key={doc.id}
                                onClick={() => handleOpenPdf(doc.name)}
                                className={`p-4 rounded-lg border border-capsule-light bg-capsule-light/20 hover:bg-capsule-light/50 cursor-pointer transition-all group ${selectedDoc === doc.name ? 'border-capsule-accent bg-capsule-light/80' : ''}`}
                            >
                                <div className="flex items-start justify-between">
                                    <div className="flex items-center space-x-3">
                                        <div className="p-2 bg-capsule-dark rounded-md text-capsule-accent">
                                            <FileText className="w-6 h-6" />
                                        </div>
                                        <div>
                                            <h3 className="font-medium text-capsule-text group-hover:text-white transition-colors">{doc.name}</h3>
                                            <p className="text-xs text-capsule-muted">{doc.size} • {doc.date}</p>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* PDF Viewer / Preview Area */}
                {selectedDoc && (
                    <div className="flex-[2] bg-capsule-dark border border-capsule-light rounded-lg overflow-hidden flex flex-col">
                        <div className="p-3 border-b border-capsule-light bg-capsule-light/10 flex justify-between items-center">
                            <span className="font-medium text-sm">{selectedDoc}</span>
                            <div className="flex space-x-2">
                                <button className="p-1.5 hover:bg-capsule-light rounded text-capsule-muted hover:text-white" onClick={() => setSelectedDoc(null)}>Close</button>
                            </div>
                        </div>
                        <div className="flex-1 bg-black/50 p-8 overflow-auto flex justify-center">
                            {loading ? (
                                <div className="animate-pulse text-capsule-muted">Rendering...</div>
                            ) : pageImage ? (
                                <img src={pageImage} alt="PDF Page" className="shadow-2xl max-w-full h-auto object-contain" />
                            ) : (
                                <div className="text-capsule-muted">No preview available</div>
                            )}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default Documents;
