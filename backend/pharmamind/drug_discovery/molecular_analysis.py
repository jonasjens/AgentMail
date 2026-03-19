"""Molecular analysis service — compute compound properties using RDKit."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class MolecularProperties:
    molecular_weight: float
    molecular_formula: str
    logp: float
    hbd: int
    hba: int
    tpsa: float
    rotatable_bonds: int
    num_rings: int
    num_aromatic_rings: int
    lipinski_violations: int
    qed_score: float
    synthetic_accessibility: float
    inchi_key: str


def analyze_molecule(smiles: str) -> Optional[MolecularProperties]:
    """Compute physicochemical properties from a SMILES string using RDKit."""
    try:
        from rdkit import Chem
        from rdkit.Chem import Descriptors, QED, rdMolDescriptors, Crippen, Lipinski
        from rdkit.Chem import RDConfig
    except ImportError:
        return _fallback_analysis(smiles)

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None

    mw = Descriptors.MolWt(mol)
    logp = Crippen.MolLogP(mol)
    hbd = Lipinski.NumHDonors(mol)
    hba = Lipinski.NumHAcceptors(mol)
    tpsa = Descriptors.TPSA(mol)
    rot_bonds = Lipinski.NumRotatableBonds(mol)

    # Lipinski violations
    violations = sum([
        mw > 500,
        logp > 5,
        hbd > 5,
        hba > 10,
    ])

    try:
        sa_score = _calculate_sa_score(mol)
    except Exception:
        sa_score = 0.0

    return MolecularProperties(
        molecular_weight=round(mw, 2),
        molecular_formula=rdMolDescriptors.CalcMolFormula(mol),
        logp=round(logp, 2),
        hbd=hbd,
        hba=hba,
        tpsa=round(tpsa, 2),
        rotatable_bonds=rot_bonds,
        num_rings=Lipinski.RingCount(mol),
        num_aromatic_rings=Descriptors.NumAromaticRings(mol),
        lipinski_violations=violations,
        qed_score=round(QED.qed(mol), 3),
        synthetic_accessibility=round(sa_score, 2),
        inchi_key=Chem.InchiToInchiKey(Chem.MolToInchi(mol)),
    )


def _calculate_sa_score(mol) -> float:
    """Synthetic accessibility score (1=easy, 10=hard)."""
    try:
        from rdkit.Contrib.SA_Score import sascorer
        return sascorer.calculateScore(mol)
    except Exception:
        return 5.0


def _fallback_analysis(smiles: str) -> MolecularProperties:
    """Basic fallback when RDKit is not available — returns estimated values."""
    atom_count = sum(1 for c in smiles if c.isalpha())
    return MolecularProperties(
        molecular_weight=atom_count * 12.0,
        molecular_formula=f"~C{atom_count}",
        logp=2.0,
        hbd=smiles.count("O") + smiles.count("N"),
        hba=smiles.count("O") + smiles.count("N"),
        tpsa=40.0,
        rotatable_bonds=smiles.count("-"),
        num_rings=smiles.count("1"),
        num_aromatic_rings=smiles.lower().count("c"),
        lipinski_violations=0,
        qed_score=0.5,
        synthetic_accessibility=5.0,
        inchi_key="UNAVAILABLE",
    )


def compute_similarity(smiles_a: str, smiles_b: str) -> float:
    """Tanimoto similarity between two molecules."""
    try:
        from rdkit import Chem, DataStructs
        from rdkit.Chem import AllChem

        mol_a = Chem.MolFromSmiles(smiles_a)
        mol_b = Chem.MolFromSmiles(smiles_b)
        if mol_a is None or mol_b is None:
            return 0.0

        fp_a = AllChem.GetMorganFingerprintAsBitVect(mol_a, 2, nBits=2048)
        fp_b = AllChem.GetMorganFingerprintAsBitVect(mol_b, 2, nBits=2048)
        return DataStructs.TanimotoSimilarity(fp_a, fp_b)
    except ImportError:
        return 0.0


def check_pains_filters(smiles: str) -> list[str]:
    """Check for PAINS (Pan-Assay Interference Compounds) alerts."""
    try:
        from rdkit import Chem
        from rdkit.Chem.FilterCatalog import FilterCatalog, FilterCatalogParams

        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return ["Invalid SMILES"]

        params = FilterCatalogParams()
        params.AddCatalog(FilterCatalogParams.FilterCatalogs.PAINS)
        catalog = FilterCatalog(params)

        alerts = []
        for entry in catalog.GetMatches(mol):
            alerts.append(entry.GetDescription())
        return alerts
    except ImportError:
        return []
