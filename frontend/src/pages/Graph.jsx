import React, { useEffect, useState, useRef } from 'react';
import ForceGraph2D from 'react-force-graph-2d';
import TopBar from '../components/TopBar';
import { executeCommand } from '../api';

const Graph = () => {
    const [graphData, setGraphData] = useState({ nodes: [], links: [] });
    const wrapperRef = useRef();
    const [dimensions, setDimensions] = useState({ w: 800, h: 600 });

    useEffect(() => {
        // Fetch graph data from backend
        const fetchGraph = async () => {
            try {
                // Using graph.query to get all nodes/edges (mock query for now)
                const result = await executeCommand({
                    action: 'graph.query',
                    query: 'MATCH (n) OPTIONAL MATCH (n)-[r]->(m) RETURN n, r, m LIMIT 100' // Cypher-like or just a command
                });

                if (result.status === 'success' && result.data) {
                    // Transform backend format to react-force-graph format if needed
                    // Assuming result.data matches { nodes: [], links: [] } for this demo
                    setGraphData(result.data);
                } else {
                     // Fallback mock data if backend empty
                    setGraphData({
                        nodes: [
                            { id: 'Paper_A', group: 1, val: 10 },
                            { id: 'Concept_X', group: 2, val: 5 },
                            { id: 'Author_Y', group: 3, val: 5 }
                        ],
                        links: [
                            { source: 'Paper_A', target: 'Concept_X' },
                            { source: 'Paper_A', target: 'Author_Y' }
                        ]
                    });
                }
            } catch (e) {
                console.error("Graph fetch failed, using mock", e);
                setGraphData({
                    nodes: [
                        { id: 'Error_Fetching', group: 1 },
                        { id: 'Backend', group: 2 }
                    ],
                    links: [{ source: 'Error_Fetching', target: 'Backend' }]
                });
            }
        };

        fetchGraph();

        // Resize handler
        const handleResize = () => {
            if (wrapperRef.current) {
                setDimensions({
                    w: wrapperRef.current.offsetWidth,
                    h: wrapperRef.current.offsetHeight
                });
            }
        };

        window.addEventListener('resize', handleResize);
        handleResize(); // Initial

        return () => window.removeEventListener('resize', handleResize);
    }, []);

    return (
        <div className="flex flex-col h-full">
            <TopBar title="Knowledge Graph" />
            <div className="flex-1 relative overflow-hidden bg-black" ref={wrapperRef}>
                <ForceGraph2D
                    width={dimensions.w}
                    height={dimensions.h}
                    graphData={graphData}
                    nodeLabel="id"
                    nodeColor={node => {
                        if (node.group === 1) return '#3b82f6';
                        if (node.group === 2) return '#10b981';
                        return '#ef4444';
                    }}
                    linkColor={() => '#475569'}
                    backgroundColor="#0f172a"
                />

                <div className="absolute bottom-4 right-4 bg-capsule-light/80 p-4 rounded-lg backdrop-blur border border-capsule-light max-w-xs">
                    <h3 className="font-bold text-sm mb-2">Legend</h3>
                    <div className="flex items-center space-x-2 text-xs mb-1">
                        <span className="w-3 h-3 rounded-full bg-blue-500"></span>
                        <span>Documents</span>
                    </div>
                    <div className="flex items-center space-x-2 text-xs">
                        <span className="w-3 h-3 rounded-full bg-green-500"></span>
                        <span>Concepts</span>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Graph;
