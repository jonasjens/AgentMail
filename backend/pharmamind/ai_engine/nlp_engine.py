"""NLP engine for biomedical text analysis."""

import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class Entity:
    text: str
    entity_type: str  # drug, disease, gene, protein, pathway
    start: int
    end: int
    confidence: float


@dataclass
class Relationship:
    subject: Entity
    predicate: str  # treats, inhibits, activates, causes, associated_with
    object: Entity
    confidence: float
    source_text: str


class BiomedicalNLP:
    """NLP pipeline for biomedical text processing.

    In production, uses:
    - PubMedBERT / BioGPT for named entity recognition
    - BioBERT for relationship extraction
    - SciBERT for document classification
    - Sentence-BERT for semantic search

    This implementation provides rule-based fallbacks.
    """

    # Common biomedical entity patterns
    GENE_PATTERN = re.compile(r"\b([A-Z][A-Z0-9]{1,6})\b")
    DRUG_PATTERN = re.compile(r"\b\w+(?:mab|nib|lib|vir|zole|statin|pril|sartan|olol)\b", re.I)
    DISEASE_KEYWORDS = [
        "cancer", "tumor", "carcinoma", "lymphoma", "leukemia",
        "diabetes", "alzheimer", "parkinson", "fibrosis",
        "arthritis", "asthma", "hepatitis", "syndrome",
    ]

    def extract_entities(self, text: str) -> list[Entity]:
        """Extract biomedical named entities from text."""
        entities = []

        # Drug names
        for match in self.DRUG_PATTERN.finditer(text):
            entities.append(Entity(
                text=match.group(),
                entity_type="drug",
                start=match.start(),
                end=match.end(),
                confidence=0.75,
            ))

        # Gene symbols
        for match in self.GENE_PATTERN.finditer(text):
            symbol = match.group()
            if len(symbol) >= 2 and symbol not in {"IN", "OF", "TO", "OR", "AN", "AS", "AT", "BY", "IF", "IS", "IT", "NO", "ON", "SO", "UP", "WE"}:
                entities.append(Entity(
                    text=symbol,
                    entity_type="gene",
                    start=match.start(),
                    end=match.end(),
                    confidence=0.5,
                ))

        # Diseases
        text_lower = text.lower()
        for keyword in self.DISEASE_KEYWORDS:
            idx = text_lower.find(keyword)
            while idx != -1:
                # Expand to capture full disease name
                start = max(0, text_lower.rfind(" ", max(0, idx - 30), idx) + 1)
                end = text_lower.find(" ", idx + len(keyword))
                if end == -1:
                    end = len(text)

                entities.append(Entity(
                    text=text[start:end].strip(),
                    entity_type="disease",
                    start=start,
                    end=end,
                    confidence=0.7,
                ))
                idx = text_lower.find(keyword, idx + 1)

        return entities

    def extract_relationships(self, text: str) -> list[Relationship]:
        """Extract entity relationships from text."""
        entities = self.extract_entities(text)
        relationships = []

        # Simple co-occurrence based relationship extraction
        predicate_patterns = {
            "treats": ["treat", "therapeutic", "effective against", "approved for"],
            "inhibits": ["inhibit", "block", "suppress", "antagoni"],
            "activates": ["activat", "stimulat", "agonist", "upregulat"],
            "causes": ["cause", "induce", "lead to", "result in"],
            "associated_with": ["associated", "correlat", "linked to", "implicated"],
        }

        text_lower = text.lower()
        for i, subj in enumerate(entities):
            for obj in entities[i + 1:]:
                if subj.entity_type == obj.entity_type:
                    continue

                # Check for relationship indicators between entities
                between = text_lower[min(subj.end, obj.end):max(subj.start, obj.start)]
                for predicate, patterns in predicate_patterns.items():
                    if any(p in between for p in patterns):
                        relationships.append(Relationship(
                            subject=subj,
                            predicate=predicate,
                            object=obj,
                            confidence=0.5,
                            source_text=text[subj.start:obj.end],
                        ))
                        break

        return relationships

    def summarize_abstract(self, abstract: str) -> dict:
        """Extract structured information from a scientific abstract."""
        entities = self.extract_entities(abstract)
        relationships = self.extract_relationships(abstract)

        return {
            "entities": {
                "drugs": [e.text for e in entities if e.entity_type == "drug"],
                "genes": [e.text for e in entities if e.entity_type == "gene"],
                "diseases": [e.text for e in entities if e.entity_type == "disease"],
            },
            "relationships": [
                {
                    "subject": r.subject.text,
                    "predicate": r.predicate,
                    "object": r.object.text,
                }
                for r in relationships
            ],
            "entity_count": len(entities),
            "relationship_count": len(relationships),
        }
