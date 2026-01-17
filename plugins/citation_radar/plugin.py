from typing import Dict, Any, List
from collections import Counter
from plugins.base_plugin import BasePlugin
from core.state_manager import state_manager

class RadarPlugin(BasePlugin):
    async def initialize(self, context: Dict[str, Any]):
        self.log("Initializing Citation Radar")
        self.register_command("radar.analyze", self.analyze)

    async def cleanup(self):
        self.log("Cleaning up Radar")

    async def analyze(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze citation impact.
        Reads state from 'citation_manager'.
        """
        citations = await state_manager.get("citation_manager", "citations", [])
        if not citations:
            return {"count": 0, "top_authors": [], "years": {}}

        authors = [c.get("author") for c in citations if c.get("author")]
        years = [c.get("year") for c in citations if c.get("year")]

        author_counts = Counter(authors).most_common(5)
        year_counts = dict(Counter(years))

        return {
            "total_citations": len(citations),
            "top_authors": author_counts,
            "years_distribution": year_counts
        }
