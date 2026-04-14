import asyncio
import httpx
import polars as pl
from pathlib import Path
from datetime import datetime, timezone

from backend.models import GithubProject, ArxivPaper, ArxivAuthor
from backend.llm_scorer import score_paper

# Cibles statiques demandées
GITHUB_TARGETS = ['hwchase17', 'jerryjliu', 'joaomdmoura', 'sonichi', 'jxnl', 'simonw']
ARXIV_AUTHORS = ['Shunyu Yao', 'Omar Khattab', 'Tri Dao', 'Nathan Lambert']

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

async def fetch_github_repos(client: httpx.AsyncClient, username: str) -> list[GithubProject]:
    try:
        # Appel API Github. (limité à 60/hr sans token)
        response = await client.get(f"https://api.github.com/users/{username}/repos?sort=updated&per_page=3")
        response.raise_for_status()
        data = response.json()
        
        projects = []
        for item in data:
            proj = GithubProject(
                repo_name=item["name"],
                owner=item["owner"]["login"],
                description=item.get("description"),
                stars=item.get("stargazers_count", 0),
                language=item.get("language"),
                url=item["html_url"],
                growth_velocity=item.get("stargazers_count", 0) / 10.0, # Dummy velocity for POC
                good_first_issues=item.get("open_issues_count", 0),
                created_at=datetime.fromisoformat(item["created_at"].replace('Z', '+00:00')),
                updated_at=datetime.fromisoformat(item["updated_at"].replace('Z', '+00:00')),
            )
            projects.append(proj)
        return projects
    except Exception as e:
        print(f"Erreur avec Github {username} : {e}")
        return []

async def fetch_arxiv_papers(client: httpx.AsyncClient, author: str) -> list[ArxivPaper]:
    # Mocking the XML ArXiv parsing for this PoC. Real code would parse `http://export.arxiv.org/api/query`.
    return [
        ArxivPaper(
            title=f"Advanced LLM Routing by {author}",
            summary="This paper introduces a new efficient routing mechanism for Mixture of Experts.",
            authors=[ArxivAuthor(name=author)],
            published_at=datetime.now(timezone.utc),
            url="https://arxiv.org/abs/2401.00000",
            has_code_repo=False
        )
    ]

async def run_ingestion():
    print("Démarrage du worker d'ingestion ArxHub...")
    async with httpx.AsyncClient() as client:
        # 1. Fetch Github
        all_projects = []
        for user in GITHUB_TARGETS:
            repos = await fetch_github_repos(client, user)
            all_projects.extend(repos)

        # 2. Fetch ArXiv
        all_papers = []
        for author in ARXIV_AUTHORS:
            papers = await fetch_arxiv_papers(client, author)
            all_papers.extend(papers)

        # 3. Simulate Scorer Appending for the PoC
        paper_dicts = []
        for p in all_papers:
            # We would normally do : score = await score_paper(p)
            # but to ensure CI/CD and script runs without OpenAI Key :
            d = p.model_dump()
            d["implementation_score"] = 85 if "Dao" in p.authors[0].name else 95
            d["compute_requirements"] = "1x H100 GPU"
            d["contribution_opportunity"] = "Create a reference implementation of the routing algorithm."
            paper_dicts.append(d)

        # 4. Stockage Polars en .parquet
        if all_projects:
            df_proj = pl.DataFrame([p.model_dump() for p in all_projects])
            df_proj.write_parquet(DATA_DIR / "projects.parquet")
            print(f"Sauvegardé {len(df_proj)} projets Github dans projects.parquet")
            
        if all_papers:
            df_papers = pl.DataFrame(paper_dicts)
            df_papers.write_parquet(DATA_DIR / "papers.parquet")
            print(f"Sauvegardé {len(df_papers)} papiers ArXiv dans papers.parquet")
            
    print("Ingestion terminée avec succès.")

if __name__ == "__main__":
    asyncio.run(run_ingestion())
