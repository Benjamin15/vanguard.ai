import pytest
from unittest.mock import AsyncMock, patch
from datetime import datetime, timezone
from backend.models import ArxivPaper, ArxivAuthor, ScoringResult
from backend.llm_scorer import score_paper, score_project

@pytest.mark.asyncio
async def test_score_paper_mocked():
    # Setup test paper
    paper = ArxivPaper(
        title="Attention is All You Need",
        summary="We propose a new simple network architecture, the Transformer...",
        authors=[ArxivAuthor(name="Ashish Vaswani")],
        published_at=datetime.now(timezone.utc),
        url="https://arxiv.org/abs/1706.03762"
    )
    
    # Setup expected structured response from mock
    expected_result = ScoringResult(
        implementation_score=90,
        compute_requirements="1x H100 GPU",
        contribution_opportunity="Implement a standalone standard transformer from scratch"
    )
    
    # Patch the Instructor/OpenAI create method to avoid real API calls
    with patch('backend.llm_scorer.client.chat.completions.create', new_callable=AsyncMock) as mock_create:
        mock_create.return_value = expected_result
        
        result = await score_paper(paper)
        
        # Verify structure
        assert isinstance(result, ScoringResult)
        assert result.implementation_score == 90
        assert result.compute_requirements == "1x H100 GPU"
        assert result.contribution_opportunity == "Implement a standalone standard transformer from scratch"
        
        # Verify it was called exactly once
        mock_create.assert_called_once()
        
        # Verify part of the payload
        call_kwargs = mock_create.call_args.kwargs
        assert call_kwargs["response_model"] == ScoringResult
        assert "Attention is All You Need" in call_kwargs["messages"][1]["content"]

@pytest.mark.asyncio
async def test_score_project_mocked():
    expected_result = ScoringResult(
        implementation_score=40,
        compute_requirements="Low (Standard CPU)",
        contribution_opportunity="Fix 20 good first issues"
    )
    
    with patch('backend.llm_scorer.client.chat.completions.create', new_callable=AsyncMock) as mock_create:
        mock_create.return_value = expected_result
        
        result = await score_project("A highly active CLI tool built in Rust")
        
        assert result.implementation_score == 40
        assert result.contribution_opportunity == "Fix 20 good first issues"
