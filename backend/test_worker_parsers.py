import pytest
from bs4 import BeautifulSoup # optional but typical, here we'll mock httpx directly
from unittest.mock import AsyncMock, patch
from backend.worker import fetch_github_repos

@pytest.mark.asyncio
async def test_fetch_github_repos_mocked():
    # Example mocked payload from Github API
    mock_payload = [
        {
            "name": "langchain",
            "owner": {"login": "hwchase17"},
            "description": "Building apps with LLMs",
            "stargazers_count": 10000,
            "language": "Python",
            "html_url": "https://github.com/hwchase17/langchain",
            "open_issues_count": 50,
            "created_at": "2022-10-01T00:00:00Z",
            "updated_at": "2023-10-01T00:00:00Z"
        }
    ]
    
    mock_response = AsyncMock()
    mock_response.json.return_value = mock_payload
    mock_response.raise_for_status.return_value = None
    
    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    
    repos = await fetch_github_repos(mock_client, "hwchase17")
    
    assert len(repos) == 1
    assert repos[0].repo_name == "langchain"
    assert repos[0].stars == 10000
    assert repos[0].growth_velocity == 1000.0 # logic implemented
