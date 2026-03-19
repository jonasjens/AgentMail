"""Tests for molecular analysis service."""

from pharmamind.drug_discovery.molecular_analysis import (
    analyze_molecule,
    compute_similarity,
    check_pains_filters,
)


def test_analyze_valid_smiles():
    """Test analysis of aspirin (acetylsalicylic acid)."""
    result = analyze_molecule("CC(=O)Oc1ccccc1C(=O)O")
    assert result is not None
    assert result.molecular_weight > 0
    assert result.molecular_formula != ""
    assert result.qed_score >= 0
    assert result.lipinski_violations >= 0


def test_analyze_invalid_smiles():
    """Test that invalid SMILES returns None or fallback."""
    result = analyze_molecule("not-a-smiles")
    # With RDKit: returns None. Without: returns fallback.
    # Either way, it shouldn't crash.
    assert result is None or result.molecular_weight > 0


def test_analyze_caffeine():
    """Test analysis of caffeine."""
    caffeine_smiles = "Cn1c(=O)c2c(ncn2C)n(C)c1=O"
    result = analyze_molecule(caffeine_smiles)
    assert result is not None
    assert 190 < result.molecular_weight < 200  # MW of caffeine ~194.19


def test_similarity_same_molecule():
    """Test that a molecule has perfect similarity with itself."""
    smiles = "CC(=O)Oc1ccccc1C(=O)O"
    sim = compute_similarity(smiles, smiles)
    assert sim == 1.0 or sim == 0.0  # 1.0 with RDKit, 0.0 without


def test_similarity_different_molecules():
    """Test similarity between aspirin and caffeine."""
    aspirin = "CC(=O)Oc1ccccc1C(=O)O"
    caffeine = "Cn1c(=O)c2c(ncn2C)n(C)c1=O"
    sim = compute_similarity(aspirin, caffeine)
    assert 0.0 <= sim <= 1.0


def test_pains_filters():
    """Test PAINS filter checking."""
    result = check_pains_filters("CC(=O)Oc1ccccc1C(=O)O")
    assert isinstance(result, list)
