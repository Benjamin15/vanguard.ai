import pytest
from datetime import datetime, timezone
from pydantic import ValidationError
from backend.models import GithubProject, ArxivPaper, ArxivAuthor, ScoringResult

def test_github_project_validation():
    # Test valid payload
    proj = GithubProject(
        repo_name="instructor",
        owner="jxnl",
        url="https://github.com/jxnl/instructor",
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )
    assert proj.repo_name == "instructor"
    assert proj.growth_velocity == 0.0  # default
    assert proj.good_first_issues == 0  # default

    # Test invalid payload (missing required fields)
    with pytest.raises(ValidationError):
        GithubProject(repo_name="fail")  # Missing owner, url, created_at, updated_at

def test_arxiv_paper_validation():
    paper = ArxivPaper(
        title="Test Paper",
        summary="A summary",
        authors=[ArxivAuthor(name="Author A")],
        published_at=datetime.now(timezone.utc),
        url="http://arxiv.org/abs/test"
    )
    assert paper.has_code_repo is False
    assert len(paper.authors) == 1

def test_scoring_result_validation():
    # Valid
    score = ScoringResult(
        implementation_score=85,
        compute_requirements="Local GPU (e.g., RTX 4090)",
        contribution_opportunity="High chance for a novel framework"
    )
    assert score.implementation_score == 85
    
    # Invalid (score out of bounds)
    with pytest.raises(ValidationError) as exc_info:
        ScoringResult(
            implementation_score=105,
            compute_requirements="Local",
            contribution_opportunity="High"
        )
    assert "less than or equal to 100" in str(exc_info.value)

    # Invalid (score negative)
    with pytest.raises(ValidationError):
        ScoringResult(
            implementation_score=-10,
            compute_requirements="Local",
            contribution_opportunity="Low"
        )
