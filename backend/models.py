from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List
from datetime import datetime

class GithubProject(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    
    repo_name: str = Field(..., description="Name of the repository")
    owner: str = Field(..., description="Owner of the repository")
    description: Optional[str] = None
    stars: int = 0
    forks: int = 0
    language: Optional[str] = None
    suggested_issue: Optional[str] = None
    url: str
    growth_velocity: float = Field(default=0.0, description="Metric for star growth over time")
    good_first_issues: int = Field(default=0, description="Number of good first issues available")
    created_at: datetime
    updated_at: datetime

class ArxivAuthor(BaseModel):
    name: str

class ArxivPaper(BaseModel):
    title: str = Field(..., description="Title of the research paper")
    summary: str = Field(..., description="Abstract or summary of the paper")
    authors: List[ArxivAuthor]
    published_at: datetime
    url: str
    pdf_url: Optional[str] = None
    has_code_repo: bool = Field(default=False, description="Whether an official repository exists")

class ScoringResult(BaseModel):
    implementation_score: int = Field(
        ..., 
        ge=0, 
        le=100, 
        description="Feasibility score of implementing this paper based on available information, from 0 (impossible) to 100 (trivial)."
    )
    compute_requirements: str = Field(
        ..., 
        description="Estimation of compute requirements (e.g., '1x H100', 'Local Mac Mac M2', 'High-end cluster')."
    )
    contribution_opportunity: str = Field(
        ..., 
        description="Brief description of the opportunity for open-source contribution or novel implementation."
    )
