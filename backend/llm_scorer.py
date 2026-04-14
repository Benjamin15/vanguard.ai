import os
import instructor
from openai import AsyncOpenAI
from models import ArxivPaper, ScoringResult

# Initialise OpenAI pointé vers l'Ollama local
client = instructor.from_openai(
    AsyncOpenAI(
        base_url="http://localhost:11434/v1",
        api_key="ollama" # La clé n'a aucune importance en local
    ),
    mode=instructor.Mode.JSON
)

async def score_paper(paper: ArxivPaper) -> ScoringResult:
    """
    Evaluates an ArxivPaper using an LLM to assess its implementation feasibility, 
    compute requirements, and contribution opportunity.
    """
    prompt = f"""
    Analyze the following academic paper and evaluate its technical feasibility for implementation as an open-source project.

    Title: {paper.title}
    Abstract: {paper.summary}
    Authors: {', '.join([a.name for a in paper.authors])}
    """
    
    scoring: ScoringResult = await client.chat.completions.create(
        model="llama3",
        response_model=ScoringResult,
        messages=[
            {
                "role": "system", 
                "content": "You are a senior AI engineer assessing the feasibility of implementing research papers. You must be extremely precise in evaluating technical requirements."
            },
            {
                "role": "user", 
                "content": prompt
            },
        ],
    )
    
    return scoring

async def score_project(description: str) -> ScoringResult:
    """
    Similar LLM evaluation but focused on an existing Github project's contribution opportunity.
    """
    scoring: ScoringResult = await client.chat.completions.create(
        model="llama3",
        response_model=ScoringResult,
        messages=[
            {
                "role": "system", 
                "content": "You are a senior AI developer analyzing open source GitHub projects to find high-impact contribution opportunities."
            },
            {
                "role": "user", 
                "content": f"Analyze this project description for contribution opportunities:\n\n{description}"
            },
        ],
    )
    return scoring
