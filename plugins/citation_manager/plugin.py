from typing import Dict, Any, List
from plugins.base_plugin import BasePlugin

class CitationPlugin(BasePlugin):
    async def initialize(self, context: Dict[str, Any]):
        self.log("Initializing Citation Manager")
        self.register_command("citations.add", self.add_citation)
        self.register_command("citations.list", self.list_citations)

    async def cleanup(self):
        self.log("Cleaning up Citation Manager")

    async def add_citation(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add a citation.
        Args:
            source: str
            author: str
            year: int
        """
        citation = {
            "source": args.get("source"),
            "author": args.get("author"),
            "year": args.get("year"),
        }

        citations = await self.get_state("citations", [])
        citations.append(citation)
        await self.set_state("citations", citations)

        self.log(f"Added citation: {citation['source']}")
        return citation

    async def list_citations(self, args: Dict[str, Any]) -> List[Dict[str, Any]]:
        return await self.get_state("citations", [])
