import pytest
import polars as pl
from pathlib import Path
from backend.models import ArxivAuthor, ArxivPaper
from datetime import datetime, timezone

def test_writing_and_reading_polars_parquet(tmp_path: Path):
    paper = ArxivPaper(
        title="Polars Test Paper",
        summary="Testing Parquet I/O",
        authors=[ArxivAuthor(name="Test Author")],
        published_at=datetime.now(timezone.utc),
        url="http://test",
        has_code_repo=False
    )
    
    d = paper.model_dump()
    d["implementation_score"] = 99
    d["compute_requirements"] = "Low"
    d["contribution_opportunity"] = "Test"
    
    df = pl.DataFrame([d])
    
    parquet_path = tmp_path / "test.parquet"
    df.write_parquet(parquet_path)
    
    assert parquet_path.exists()
    
    # Read lazily
    df_read = pl.scan_parquet(parquet_path).collect()
    assert len(df_read) == 1
    
    row = df_read.to_dicts()[0]
    assert row["title"] == "Polars Test Paper"
    assert row["implementation_score"] == 99
