import asyncio
import httpx
import xml.etree.ElementTree as ET
import polars as pl
from pathlib import Path
from datetime import datetime, timezone

from models import GithubProject, ArxivPaper, ArxivAuthor
from llm_scorer import score_paper

# Cibles statiques demandées
GITHUB_TARGETS = ['hwchase17', 'jerryjliu', 'joaomdmoura', 'sonichi', 'jxnl', 'simonw']
# Mots-clés ou auteurs pour ArXiv
ARXIV_AUTHORS = ['Shunyu Yao', 'Omar Khattab']

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

async def fetch_github_repos(client: httpx.AsyncClient, username: str) -> list[GithubProject]:
    try:
        response = await client.get(f"https://api.github.com/users/{username}/repos?sort=updated&per_page=10")
        response.raise_for_status()
        data = response.json()
        
        projects = []
        for item in data:
            suggested_issue = None
            if item.get("open_issues_count", 0) > 0:
                try:
                    iss_res = await client.get(f"https://api.github.com/repos/{item['owner']['login']}/{item['name']}/issues?per_page=1&state=open")
                    if iss_res.status_code == 200:
                        issues_data = iss_res.json()
                        if issues_data:
                            suggested_issue = issues_data[0]["title"]
                except:
                    pass

            proj = GithubProject(
                repo_name=item["name"],
                owner=item["owner"]["login"],
                description=item.get("description"),
                stars=item.get("stargazers_count", 0),
                forks=item.get("forks_count", 0),
                language=item.get("language"),
                suggested_issue=suggested_issue,
                url=item["html_url"],
                growth_velocity=item.get("stargazers_count", 0) / 10.0,
                good_first_issues=item.get("open_issues_count", 0),
                created_at=datetime.fromisoformat(item["created_at"].replace('Z', '+00:00')),
                updated_at=datetime.fromisoformat(item["updated_at"].replace('Z', '+00:00')),
            )
            projects.append(proj)
        return projects
    except Exception as e:
        print(f"Erreur HTTPX Github pour {username} : {e}")
        return []

async def fetch_arxiv_papers(client: httpx.AsyncClient, author: str) -> list[ArxivPaper]:
    try:
        # Vraie API ArXiv (Atom XML feed)
        search_query = f'au:{author.replace(" ", "+")}'
        url = f'http://export.arxiv.org/api/query?search_query={search_query}&max_results=5&sortBy=submittedDate&sortOrder=descending'
        response = await client.get(url, follow_redirects=True)
        response.raise_for_status()
        
        root = ET.fromstring(response.text)
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        
        papers = []
        for entry in root.findall('atom:entry', ns):
            title = entry.find('atom:title', ns).text.strip().replace('\n', ' ')
            summary = entry.find('atom:summary', ns).text.strip().replace('\n', ' ')
            published_str = entry.find('atom:published', ns).text
            published_at = datetime.fromisoformat(published_str.replace('Z', '+00:00'))
            paper_url = entry.find('atom:id', ns).text
            
            # Fetch authors
            authors = []
            for author_node in entry.findall('atom:author', ns):
                name = author_node.find('atom:name', ns).text
                authors.append(ArxivAuthor(name=name))
                
            papers.append(ArxivPaper(
                title=title,
                summary=summary,
                authors=authors,
                published_at=published_at,
                url=paper_url,
                has_code_repo=False
            ))
            
        return papers
    except Exception as e:
        print(f"Erreur HTTPX ArXiv pour {author} : {e}")
        return []

async def run_ingestion():
    print("Démarrage du worker d'ingestion vanguard.ai (Mode IA Locale Llama 3)...")
    async with httpx.AsyncClient() as client:
        # 1. Fetch Github
        print("Chargement Github...")
        all_projects = []
        for user in GITHUB_TARGETS:
            repos = await fetch_github_repos(client, user)
            all_projects.extend(repos)

        # 2. Fetch ArXiv
        print("Chargement ArXiv...")
        all_papers = []
        for author in ARXIV_AUTHORS:
            papers = await fetch_arxiv_papers(client, author)
            all_papers.extend(papers)

        # 3. Application du LLM Local Llama 3 (Ollama)
        print("Évaluation IA locale en cours (cela peut prendre quelques secondes par article)...")
        paper_dicts = []
        for p in all_papers:
            d = p.model_dump()
            try:
                # Appel du modèle local via instructor/Ollama
                score_result = await score_paper(p)
                d["implementation_score"] = score_result.implementation_score
                d["compute_requirements"] = score_result.compute_requirements
                d["contribution_opportunity"] = score_result.contribution_opportunity
                print(f"✅ Évalué: {p.title[:40]}... -> Score: {score_result.implementation_score}")
            except Exception as e:
                print(f"❌ Erreur IA ignorée sur {p.title[:40]}... (sauvegarde forcée)")
                d["implementation_score"] = 50
                d["compute_requirements"] = "Inconnu (Erreur IA)"
                d["contribution_opportunity"] = "Non évalué car le modèle local a pris trop de temps ou a échoué."
            
            paper_dicts.append(d)

        # 4. Stockage Polars en .parquet
        if all_projects:
            df_proj = pl.DataFrame([p.model_dump() for p in all_projects])
            df_proj.write_parquet(DATA_DIR / "projects.parquet")
            print(f"Sauvegardé {len(df_proj)} projets Github.")
            
        if paper_dicts:
            df_papers = pl.DataFrame(paper_dicts)
            df_papers.write_parquet(DATA_DIR / "papers.parquet")
            print(f"Sauvegardé {len(df_papers)} papiers ArXiv.")
            
    print("Ingestion terminée avec succès.")

if __name__ == "__main__":
    asyncio.run(run_ingestion())
