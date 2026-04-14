import os
import instructor
from openai import AsyncOpenAI
from models import ArxivPaper, ScoringResult

# Initialize the OpenAI client and patch it with Instructor
# This allows us to get structured Pydantic models back gracefully.
# By default we use the standard OpenAI API but it's mockable for tests.
client = instructor.from_openai(
    AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY", "dummy_key_for_tests"))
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
        model="gpt-4o-mini",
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
        model="gpt-4o-mini",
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
