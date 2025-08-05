# NewsSense — AI News Intelligence Agent

## 📂 Overview

**NewsSense** is a multi-agent AI system that helps users:

* Track trending news
* Verify claims using simulated retrieval-augmented generation (RAG)
* Summarize news articles into concise bullet points

The system uses OpenAI agents with Logfire for tracing and Pydantic for structured validation.

## 🧠 System Architecture

### Agents:

1. **Conversation Agent** (Controller)

   * Entry point for all user queries
   * Determines intent: Trending, Fact Check, or Summarize
   * Routes queries to specialized agents
   * Logs all decisions via Logfire

2. **Trending News Agent**

   * Fetches trending news headlines by topic/category
   * Groups and ranks headlines (mocked)
   * Tool: `get_trending_news(topic: str)`

3. **Fact Checker Agent**

   * Validates user claims using simulated RAG
   * Returns verdict + supporting sources
   * Tool: `fact_check_claim(claim: str)`

4. **News Summarizer Agent**

   * Summarizes articles into 3–5 bullet points
   * Tool: `summarize_news(article_text: str)`

## 🔧 Features

* **Multi-Agent Routing:** Query intent detection and handoff to agents
* **Pydantic Validation:** All agent inputs and outputs use structured schemas
* **Logfire Integration:** Full agent behavior tracing
* **Dummy Data Tools:** Simulated headline retrieval, claim checking, and summarization

## 📅 Example Flows

| User Query                         | Routed To             | Response Example                                    |
| ---------------------------------- | --------------------- | --------------------------------------------------- |
| "What’s trending in AI today?"     | Trending News Agent   | Headlines: Meta's LLM, Musk's Grok Update           |
| "Is OpenAI partnering with Apple?" | Fact Checker Agent    | Verdict: Unconfirmed. Sources suggest ongoing talks |
| "Summarize this article: ..."      | News Summarizer Agent | 3–5 bullet points summarizing the article           |

## 📁 File Structure

```
.
├── news_sense_agents.py   # Main code with all agents and tools
├── README.md              # This file
```

## ✅ Setup Instructions

1. Clone the repo:

```bash
git clone https://github.com/your-username/NewsSense.git
cd NewsSense
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set environment variables:

```
BASE_URL=https://api.openai.com/v1
API_KEY=your-openai-api-key
MODEL_NAME=gpt-4o  # Or any supported model
```

4. Run the project:

```bash
python news_sense_agents.py
```

## 🔍 Logs and Tracing

* All agent activities are traced using Logfire
* Agent routing decisions and tool usage are recorded

## 📚 Agent I/O Schemas (Pydantic)

* `TrendingNewsResponse`
* `FactCheckResult`
* `NewsSummary`



