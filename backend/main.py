import os
import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import polars as pl
from pydantic import BaseModel

app = FastAPI(title="vanguard.ai API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
FAVORITES_FILE = DATA_DIR / "favorites.json"

if not FAVORITES_FILE.exists():
    with open(FAVORITES_FILE, "w") as f:
        json.dump([], f)

class FavoriteItem(BaseModel):
    id: str  
    type: str # 'project' or 'paper'
    data: dict

@app.get("/api/projects")
async def get_projects(min_velocity: float = 0.0):
    parquet_path = DATA_DIR / "projects.parquet"
    if not parquet_path.exists():
        return []
    
    # Lazy frame calculation via Polars (fast)
    df = (
        pl.scan_parquet(parquet_path)
        .filter(pl.col("growth_velocity") >= min_velocity)
        .sort("growth_velocity", descending=True)
        .collect()
    )
    # Return as JSON
    return df.to_dicts()

@app.get("/api/papers")
async def get_papers(min_score: int = 70):
    parquet_path = DATA_DIR / "papers.parquet"
    if not parquet_path.exists():
        return []
    
    # Lazy frame calculation via Polars (fast)
    df = (
        pl.scan_parquet(parquet_path)
        .filter((pl.col("implementation_score") >= min_score) & (~pl.col("has_code_repo")))
        .sort("implementation_score", descending=True)
        .collect()
    )
    return df.to_dicts()

@app.get("/api/favorites")
async def get_favorites():
    with open(FAVORITES_FILE, "r") as f:
        return json.load(f)

@app.post("/api/favorites")
async def add_favorite(item: FavoriteItem):
    with open(FAVORITES_FILE, "r") as f:
        favs = json.load(f)
        
    # Prevent duplicates
    if not any(f["id"] == item.id for f in favs):
        favs.append(item.model_dump())
        with open(FAVORITES_FILE, "w") as f:
            json.dump(favs, f, indent=2)
            
    return {"status": "success", "total": len(favs)}
