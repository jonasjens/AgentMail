"""Tests for biomedical NLP engine."""

from pharmamind.ai_engine.nlp_engine import BiomedicalNLP


def test_extract_drug_entities():
    nlp = BiomedicalNLP()
    text = "Imatinib is a tyrosine kinase inhibitor used to treat chronic myeloid leukemia."
    entities = nlp.extract_entities(text)

    drug_entities = [e for e in entities if e.entity_type == "drug"]
    assert len(drug_entities) > 0
    # "imatinib" ends in "nib" pattern
    assert any("matinib" in e.text.lower() for e in drug_entities)


def test_extract_disease_entities():
    nlp = BiomedicalNLP()
    text = "Patients with breast cancer were enrolled in the study."
    entities = nlp.extract_entities(text)

    disease_entities = [e for e in entities if e.entity_type == "disease"]
    assert len(disease_entities) > 0


def test_summarize_abstract():
    nlp = BiomedicalNLP()
    abstract = """
    Trastuzumab is a monoclonal antibody that targets HER2 receptor and is effective
    against HER2-positive breast cancer. Treatment with trastuzumab significantly
    improved progression-free survival in patients with metastatic disease. BRCA1
    mutations were associated with increased response rates.
    """
    result = nlp.summarize_abstract(abstract)

    assert "entities" in result
    assert "relationships" in result
    assert result["entity_count"] > 0


def test_extract_gene_entities():
    nlp = BiomedicalNLP()
    text = "EGFR and KRAS mutations are common in non-small cell lung cancer."
    entities = nlp.extract_entities(text)

    gene_entities = [e for e in entities if e.entity_type == "gene"]
    gene_names = [e.text for e in gene_entities]
    assert "EGFR" in gene_names
    assert "KRAS" in gene_names
