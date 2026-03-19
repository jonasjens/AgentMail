"""UniProt REST API integration for protein target data."""

from typing import Optional

import httpx

from pharmamind.config import get_settings

settings = get_settings()


class UniProtClient:
    """Client for UniProt REST API."""

    def __init__(self):
        self.base_url = settings.uniprot_base_url

    async def get_protein(self, uniprot_id: str) -> Optional[dict]:
        """Get protein entry by UniProt accession ID."""
        url = f"{self.base_url}/uniprotkb/{uniprot_id}.json"
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, timeout=30.0)
            if resp.status_code != 200:
                return None
            data = resp.json()
            return self._parse_entry(data)

    async def search_proteins(
        self,
        query: str,
        organism: str = "Homo sapiens",
        limit: int = 25,
    ) -> list[dict]:
        """Search UniProt for proteins."""
        url = f"{self.base_url}/uniprotkb/search"
        params = {
            "query": f"{query} AND organism_name:{organism}",
            "format": "json",
            "size": limit,
            "fields": "accession,protein_name,gene_names,organism_name,length,sequence",
        }
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, params=params, timeout=30.0)
            if resp.status_code != 200:
                return []
            data = resp.json()
            return [self._parse_entry(r) for r in data.get("results", [])]

    async def get_pdb_structures(self, uniprot_id: str) -> list[str]:
        """Get PDB IDs associated with a UniProt entry."""
        protein = await self.get_protein(uniprot_id)
        if protein:
            return protein.get("pdb_ids", [])
        return []

    def _parse_entry(self, entry: dict) -> dict:
        """Parse UniProt JSON entry."""
        # Extract protein name
        protein_desc = entry.get("proteinDescription", {})
        rec_name = protein_desc.get("recommendedName", {})
        protein_name = rec_name.get("fullName", {}).get("value", "Unknown")

        # Gene names
        genes = entry.get("genes", [])
        gene_symbol = genes[0].get("geneName", {}).get("value") if genes else None

        # PDB cross-references
        xrefs = entry.get("uniProtKBCrossReferences", [])
        pdb_ids = [x["id"] for x in xrefs if x.get("database") == "PDB"]

        # Function description
        comments = entry.get("comments", [])
        function = ""
        for c in comments:
            if c.get("commentType") == "FUNCTION":
                texts = c.get("texts", [])
                if texts:
                    function = texts[0].get("value", "")

        return {
            "accession": entry.get("primaryAccession"),
            "protein_name": protein_name,
            "gene_symbol": gene_symbol,
            "organism": entry.get("organism", {}).get("scientificName"),
            "sequence_length": entry.get("sequence", {}).get("length"),
            "sequence": entry.get("sequence", {}).get("value"),
            "pdb_ids": pdb_ids,
            "function": function,
        }
