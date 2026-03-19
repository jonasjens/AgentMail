"""ClinicalTrials.gov API v2 integration."""

from typing import Optional

import httpx

from pharmamind.config import get_settings

settings = get_settings()


class ClinicalTrialsGovClient:
    """Client for ClinicalTrials.gov API v2."""

    def __init__(self):
        self.base_url = settings.clinicaltrials_base_url

    async def search_studies(
        self,
        condition: Optional[str] = None,
        intervention: Optional[str] = None,
        sponsor: Optional[str] = None,
        phase: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 20,
    ) -> list[dict]:
        """Search for clinical studies."""
        url = f"{self.base_url}/studies"
        params = {"pageSize": limit, "format": "json"}

        query_parts = []
        if condition:
            query_parts.append(f"COND={condition}")
        if intervention:
            query_parts.append(f"INTR={intervention}")
        if sponsor:
            query_parts.append(f"LEAD={sponsor}")

        if query_parts:
            params["query.cond"] = condition or ""
            params["query.intr"] = intervention or ""

        if phase:
            params["filter.phase"] = phase
        if status:
            params["filter.overallStatus"] = status

        async with httpx.AsyncClient() as client:
            resp = await client.get(url, params=params, timeout=30.0)
            if resp.status_code != 200:
                return []
            data = resp.json()
            studies = data.get("studies", [])
            return [self._parse_study(s) for s in studies]

    async def get_study(self, nct_id: str) -> Optional[dict]:
        """Get a study by NCT ID."""
        url = f"{self.base_url}/studies/{nct_id}"
        params = {"format": "json"}
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, params=params, timeout=30.0)
            if resp.status_code != 200:
                return None
            return self._parse_study(resp.json())

    def _parse_study(self, study: dict) -> dict:
        """Parse ClinicalTrials.gov study JSON."""
        protocol = study.get("protocolSection", {})
        id_module = protocol.get("identificationModule", {})
        status_module = protocol.get("statusModule", {})
        design_module = protocol.get("designModule", {})
        eligibility = protocol.get("eligibilityModule", {})
        contacts = protocol.get("contactsLocationsModule", {})

        phases = design_module.get("phases", [])
        phase = phases[0] if phases else "N/A"

        # Extract locations
        locations = []
        for loc in contacts.get("locations", []):
            locations.append({
                "facility": loc.get("facility"),
                "city": loc.get("city"),
                "country": loc.get("country"),
            })

        return {
            "nct_id": id_module.get("nctId"),
            "title": id_module.get("briefTitle"),
            "official_title": id_module.get("officialTitle"),
            "status": status_module.get("overallStatus"),
            "phase": phase,
            "start_date": status_module.get("startDateStruct", {}).get("date"),
            "completion_date": status_module.get("completionDateStruct", {}).get("date"),
            "enrollment": design_module.get("enrollmentInfo", {}).get("count"),
            "study_type": design_module.get("studyType"),
            "eligibility_criteria": eligibility.get("eligibilityCriteria"),
            "locations": locations[:10],
        }
