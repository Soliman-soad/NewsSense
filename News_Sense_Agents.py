import os
import json
import asyncio
from datetime import datetime
from typing import List, Optional
from dataclasses import dataclass
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, OpenAIChatCompletionsModel, Runner, function_tool, set_tracing_disabled, RunContextWrapper
import logfire

logfire.configure()
logfire.instrument_openai_agents()

load_dotenv()

BASE_URL = os.getenv("BASE_URL")
API_KEY = os.getenv("API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME")

if not BASE_URL or not API_KEY:
    raise ValueError("BASE_URL and API_KEY must be set in the environment.")

client = AsyncOpenAI(base_url=BASE_URL, api_key=API_KEY)

# --- Pydantic Schemas ---

class NewsHeadline(BaseModel):
    title: str
    source: str
    url: str
    category: str

class TrendingNewsResponse(BaseModel):
    topic: str
    headlines: List[NewsHeadline]

class FactCheckResult(BaseModel):
    claim: str
    verdict: str
    sources: List[str]
    summary: str

class NewsSummary(BaseModel):
    summary_points: List[str]

@dataclass
class UserContext:
    user_id: str
    session_start: datetime = datetime.now()

# --- Tools ---

@function_tool
def get_trending_news(topic: str) -> TrendingNewsResponse:
    """Fetch trending headlines for a given topic."""
    dummy_headlines = [
        NewsHeadline(title="Meta unveils new LLM", source="TechCrunch", url="https://techcrunch.com/meta-llm", category="tech"),
        NewsHeadline(title="Elon Musk launches Grok update", source="The Verge", url="https://theverge.com/grok-update", category="tech")
    ]
    return TrendingNewsResponse(topic=topic, headlines=dummy_headlines)

@function_tool
def fact_check_claim(claim: str) -> FactCheckResult:
    """Fact-check a claim using simulated RAG."""
    dummy_sources = ["https://news.com/article1", "https://news.com/article2"]
    return FactCheckResult(
        claim=claim,
        verdict="Unconfirmed",
        sources=dummy_sources,
        summary="No official confirmation. Sources suggest ongoing talks."
    )

@function_tool
def summarize_news(article_text: str) -> NewsSummary:
    """Summarize a news article into bullet points."""
    dummy_summary = [
        "Key point 1 about the article.",
        "Key point 2 with more detail.",
        "Another important detail."  
    ]
    return NewsSummary(summary_points=dummy_summary)

# --- Agents ---

trending_news_agent = Agent[UserContext](
    name="Trending News Agent",
    instructions="""
    Fetch trending news headlines for a given topic. Group and rank headlines.
    """,
    model=OpenAIChatCompletionsModel(model=MODEL_NAME, openai_client=client),
    tools=[get_trending_news],
    output_type=TrendingNewsResponse
)

fact_checker_agent = Agent[UserContext](
    name="Fact Checker Agent",
    instructions="""
    Verify the truthfulness of claims using RAG. Provide a verdict and supporting sources.
    """,
    model=OpenAIChatCompletionsModel(model=MODEL_NAME, openai_client=client),
    tools=[fact_check_claim],
    output_type=FactCheckResult
)

news_summarizer_agent = Agent[UserContext](
    name="News Summarizer Agent",
    instructions="""
    Summarize long news articles into concise bullet points.
    """,
    model=OpenAIChatCompletionsModel(model=MODEL_NAME, openai_client=client),
    tools=[summarize_news],
    output_type=NewsSummary
)

conversation_agent = Agent[UserContext](
    name="Conversation Agent",
    instructions="""
    Interpret user queries and route to the appropriate specialist agent: Trending, Fact Check, or Summarizer.
    """,
    model=OpenAIChatCompletionsModel(model=MODEL_NAME, openai_client=client),
    handoffs=[trending_news_agent, fact_checker_agent, news_summarizer_agent]
)

# --- Main ---

async def main():
    user_context = UserContext(user_id="user_001")
    queries = [
        "What’s trending in AI today?",
        "Is OpenAI partnering with Apple?",
        "Summarize this article: OpenAI released GPT-5 with major updates..."
    ]

    for query in queries:
        print(f"\n🔍 User Query: {query}\n{'-'*50}")
        result = await Runner.run(conversation_agent, query, context=user_context)
        print(f"Response:\n{result.final_output}\n")

if __name__ == "__main__":
    asyncio.run(main())
