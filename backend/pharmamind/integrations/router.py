"""Data integration API routes."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from pharmamind.auth.dependencies import get_current_user
from pharmamind.integrations.pubchem import PubChemClient
from pharmamind.integrations.uniprot import UniProtClient
from pharmamind.integrations.clinicaltrials_gov import ClinicalTrialsGovClient
from pharmamind.models.users import User

router = APIRouter(prefix="/integrations", tags=["Data Integrations"])

pubchem = PubChemClient()
uniprot = UniProtClient()
ct_gov = ClinicalTrialsGovClient()


# --- PubChem ---


@router.get("/pubchem/compound/{name}")
async def search_pubchem(
    name: str,
    user: User = Depends(get_current_user),
):
    """Search PubChem for a compound by name."""
    result = await pubchem.search_compound(name)
    if not result:
        raise HTTPException(status_code=404, detail="Compound not found in PubChem")
    return result


@router.get("/pubchem/compound/cid/{cid}")
async def get_pubchem_compound(
    cid: int,
    user: User = Depends(get_current_user),
):
    """Get PubChem compound by CID."""
    result = await pubchem.get_by_cid(cid)
    if not result:
        raise HTTPException(status_code=404, detail="CID not found")
    return result


@router.get("/pubchem/compound/cid/{cid}/properties")
async def get_pubchem_properties(
    cid: int,
    user: User = Depends(get_current_user),
):
    """Get computed properties for a PubChem compound."""
    result = await pubchem.get_properties(cid)
    if not result:
        raise HTTPException(status_code=404, detail="Properties not found")
    return result


# --- UniProt ---


@router.get("/uniprot/protein/{uniprot_id}")
async def get_uniprot_protein(
    uniprot_id: str,
    user: User = Depends(get_current_user),
):
    """Get protein data from UniProt."""
    result = await uniprot.get_protein(uniprot_id)
    if not result:
        raise HTTPException(status_code=404, detail="Protein not found in UniProt")
    return result


@router.get("/uniprot/search")
async def search_uniprot(
    query: str,
    organism: str = "Homo sapiens",
    limit: int = 25,
    user: User = Depends(get_current_user),
):
    """Search UniProt for proteins."""
    results = await uniprot.search_proteins(query, organism, limit)
    return {"results": results, "total": len(results)}


# --- ClinicalTrials.gov ---


@router.get("/clinicaltrials/search")
async def search_clinical_trials(
    condition: Optional[str] = None,
    intervention: Optional[str] = None,
    sponsor: Optional[str] = None,
    phase: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 20,
    user: User = Depends(get_current_user),
):
    """Search ClinicalTrials.gov for studies."""
    results = await ct_gov.search_studies(
        condition=condition,
        intervention=intervention,
        sponsor=sponsor,
        phase=phase,
        status=status,
        limit=limit,
    )
    return {"studies": results, "total": len(results)}


@router.get("/clinicaltrials/{nct_id}")
async def get_clinical_trial(
    nct_id: str,
    user: User = Depends(get_current_user),
):
    """Get a specific study from ClinicalTrials.gov."""
    result = await ct_gov.get_study(nct_id)
    if not result:
        raise HTTPException(status_code=404, detail="Study not found")
    return result
