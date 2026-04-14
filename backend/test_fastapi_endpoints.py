import pytest
from fastapi.testclient import TestClient
import polars as pl
from pathlib import Path
from backend.main import app, DATA_DIR

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_mock_parquet_data():
    # Setup dummy parquet data
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    # Projects
    pl.DataFrame({
        "repo_name": ["project_fast", "project_slow"],
        "owner": ["userA", "userB"],
        "description": ["hi", "hi"],
        "stars": [1000, 100],
        "language": ["Python", "Rust"],
        "url": ["http://A", "http://B"],
        "growth_velocity": [500.0, 10.0],
        "good_first_issues": [1, 0],
        "created_at": ["2023-01-01", "2023-01-01"],
        "updated_at": ["2023-01-01", "2023-01-01"],
    }).write_parquet(DATA_DIR / "projects.parquet")
    
    # Papers
    pl.DataFrame({
        "title": ["Good Paper", "Bad Paper"],
        "summary": ["A", "B"],
        "authors": [[{"name": "Auth"}], [{"name": "Auth"}]],
        "published_at": ["2023-01-01", "2023-01-01"],
        "url": ["id1", "id2"],
        "pdf_url": [None, None],
        "has_code_repo": [False, False],
        "implementation_score": [95, 40],
        "compute_requirements": ["High", "Low"],
        "contribution_opportunity": ["Great", "None"]
    }).write_parquet(DATA_DIR / "papers.parquet")
    
    yield
    
    # Teardown
    (DATA_DIR / "projects.parquet").unlink(missing_ok=True)
    (DATA_DIR / "papers.parquet").unlink(missing_ok=True)

def test_get_projects_api_velocity_filter():
    res = client.get("/api/projects?min_velocity=100.0")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 1
    assert data[0]["repo_name"] == "project_fast"

def test_get_papers_api_score_filter():
    res = client.get("/api/papers?min_score=80")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 1
    assert data[0]["title"] == "Good Paper"
