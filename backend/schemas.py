from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Union, Dict, Any
from enum import Enum
from datetime import date

# --- Common Enums ---

class SectionType(str, Enum):
    ABSTRACT = "abstract"
    METHODS = "methods"
    RESULTS = "results"
    DISCUSSION = "discussion"
    CONCLUSION = "conclusion"
    OTHER = "other"

class ConsensusType(str, Enum):
    AGREEMENT = "agreement"
    CONFLICT = "conflict"
    UNCERTAIN = "uncertain"
    SINGLE_SOURCE = "single_source"

# --- Extraction Schemas ---

class ExtractedAsset(BaseModel):
    paper_id: str
    page_number: int = 0
    asset_type: Literal["Table", "Figure"]
    image_path: str = ""
    text_content: Optional[str] = None
    caption: str = ""
    bbox: Optional[List[float]] = Field(None, description="[x0, y0, x1, y1]")

class ExtractionResult(BaseModel):
    variable_name: str
    value: Optional[Any] = None  # Relaxed to Any to handle AI-generated comparisons/dicts
    unit: Optional[str] = None
    cohort_group: Optional[Any] = None # Relaxed to Any
    p_value: Optional[Union[float, str]] = None # Allow string like ">0.05"
    attributes: Dict[str, Any] = Field(default_factory=dict)
    relationships: List[Any] = Field(default_factory=list) # Relaxed to Any

class TableAsset(BaseModel):
    table_id: str
    caption: str = ""
    text_content: str
    paper_id: str

class PICO(BaseModel):
    population: str = ""
    intervention: str = ""
    comparison: str = ""
    outcome: str = ""

# --- Discovery Track Schemas ---

class PaperMetadata(BaseModel):
    title: str
    authors: List[str]
    journal: str
    publication_date: str
    doi: Optional[str] = None
    pmid: Optional[str] = None
    pmcid: Optional[str] = None
    abstract: str
    pdf_url: Optional[str] = None
    xml_url: Optional[str] = None
    source: Literal["PubMed", "PMC", "ArXiv"] = "PubMed"

class SearchQuery(BaseModel):
    original_hypothesis: str
    generated_query: str = Field(..., description="Boolean query string for the API")
    keywords: List[str]
    date_range_start: Optional[str] = None
    date_range_end: Optional[str] = None

class RelevanceResult(BaseModel):
    pmcid: str
    is_relevant: bool
    reason: str
    confidence_score: float = Field(..., ge=0, le=1)

# --- Graph & Knowledge Schemas ---

class Claim(BaseModel):
    relationship: str
    confidence: float
    source_paper_id: str
    source_section: SectionType = SectionType.RESULTS
    context: str
    publication_date: Optional[date] = None

class Entity(BaseModel):
    id: str
    entity_type: str
    description: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    aliases: List[str] = Field(default_factory=list)

class Relationship(BaseModel):
    source_id: str
    target_id: str
    claims: List[Claim] = Field(default_factory=list)
    consensus: ConsensusType = ConsensusType.SINGLE_SOURCE

# --- Simulation Schemas ---

class DistributionType(str, Enum):
    NORMAL = "normal"
    UNIFORM = "uniform"
    CATEGORICAL = "categorical"
    POISSON = "poisson"
    BERNOULLI = "bernoulli"
    FIXED = "fixed"

class VariableDefinition(BaseModel):
    cui: str
    name: str
    distribution_type: DistributionType
    params: Dict[str, Any] = Field(..., description="Parameters for the distribution")
    dependencies: Optional[List[str]] = None

class SimulationConfig(BaseModel):
    n_samples: int
    variables: List[VariableDefinition]
    correlation_matrix: Optional[Dict[str, Dict[str, float]]] = None
