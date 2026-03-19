"""PubChem REST API integration for compound data."""

from typing import Optional

import httpx

from pharmamind.config import get_settings

settings = get_settings()
BASE_URL = settings.pubchem_base_url


class PubChemClient:
    """Client for the PubChem PUG REST API."""

    def __init__(self):
        self.base_url = BASE_URL

    async def search_compound(self, name: str) -> Optional[dict]:
        """Search PubChem by compound name."""
        url = f"{self.base_url}/compound/name/{name}/JSON"
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, timeout=30.0)
            if resp.status_code != 200:
                return None
            data = resp.json()
            compounds = data.get("PC_Compounds", [])
            if not compounds:
                return None

            c = compounds[0]
            return self._parse_compound(c)

    async def get_by_cid(self, cid: int) -> Optional[dict]:
        """Get compound by PubChem CID."""
        url = f"{self.base_url}/compound/cid/{cid}/JSON"
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, timeout=30.0)
            if resp.status_code != 200:
                return None
            data = resp.json()
            compounds = data.get("PC_Compounds", [])
            if not compounds:
                return None
            return self._parse_compound(compounds[0])

    async def get_properties(self, cid: int) -> Optional[dict]:
        """Get computed properties for a compound."""
        properties = "MolecularFormula,MolecularWeight,CanonicalSMILES,InChIKey,XLogP,TPSA,HBondDonorCount,HBondAcceptorCount"
        url = f"{self.base_url}/compound/cid/{cid}/property/{properties}/JSON"
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, timeout=30.0)
            if resp.status_code != 200:
                return None
            data = resp.json()
            props = data.get("PropertyTable", {}).get("Properties", [])
            return props[0] if props else None

    async def similarity_search(self, smiles: str, threshold: float = 0.85) -> list[dict]:
        """Find similar compounds by structure."""
        url = f"{self.base_url}/compound/similarity/smiles/{smiles}/JSON"
        params = {"Threshold": int(threshold * 100), "MaxRecords": 20}
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, params=params, timeout=60.0)
            if resp.status_code != 200:
                return []
            data = resp.json()
            return data.get("PC_Compounds", [])

    def _parse_compound(self, compound: dict) -> dict:
        """Parse PubChem compound JSON into a clean dict."""
        props = compound.get("props", [])
        result = {"cid": compound.get("id", {}).get("id", {}).get("cid")}

        for prop in props:
            urn = prop.get("urn", {})
            label = urn.get("label", "")
            value = prop.get("value", {})

            if label == "IUPAC Name" and urn.get("name") == "Preferred":
                result["iupac_name"] = value.get("sval")
            elif label == "Molecular Formula":
                result["molecular_formula"] = value.get("sval")
            elif label == "Molecular Weight":
                result["molecular_weight"] = value.get("fval") or value.get("sval")
            elif label == "SMILES" and urn.get("name") == "Canonical":
                result["smiles"] = value.get("sval")
            elif label == "InChIKey":
                result["inchi_key"] = value.get("sval")

        return result
