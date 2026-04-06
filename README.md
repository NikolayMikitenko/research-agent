# research-agent
# Research Agent with Local Knowledge Base (RAG)

Autonomous **LLM-powered research agent** that searches the web, reads articles, searches a local knowledge base, analyzes information, and generates structured Markdown reports.

The agent now supports **RAG with hybrid retrieval**:
- **semantic search** over a local vector database
- **BM25 lexical search**
- **reranking** with a reranker model

The agent performs **multi-step reasoning with tools** and saves the final research report automatically.

---

## Ingest Demo
![Ingest Agent Demo](ingest.png)

---

## Demo

![Research Agent Demo](research_agent_demo.gif)

If the video does not render in your viewer, download `research_agent_demo.mp4`.


![Research Agent Demo](research_agent_demo.png)

---

# Installation

This project uses **uv** and dependencies defined in `pyproject.toml`.

### 1. Create environment and install dependencies

```bash
uv sync
```

---

# Prepare Local Knowledge Base

Before running the agent, ingest documents from data/ into the local vector database.

```bash
uv run python ingest.py
```

```
[INFO] Loading documents from: /Users/user/FUIB/projects/research-agent/data
[INFO] Loaded 3 documents
Generating embeddings:   0%|                                                          | 0/375 [00:00<?, ?it/s]2026-04-06 22:05:08,028 - INFO - HTTP Request: POST https://coeai.services.ai.azure.com/openai/v1/embeddings "HTTP/1.1 200 OK"
Generating embeddings:  17%|████████▎                                        | 64/375 [00:04<00:23, 12.97it/s]2026-04-06 22:05:10,076 - INFO - HTTP Request: POST https://coeai.services.ai.azure.com/openai/v1/embeddings "HTTP/1.1 200 OK"
Generating embeddings:  34%|████████████████▍                               | 128/375 [00:06<00:12, 20.50it/s]2026-04-06 22:05:11,917 - INFO - HTTP Request: POST https://coeai.services.ai.azure.com/openai/v1/embeddings "HTTP/1.1 200 OK"
Generating embeddings:  51%|████████████████████████▌                       | 192/375 [00:08<00:07, 25.27it/s]2026-04-06 22:05:13,658 - INFO - HTTP Request: POST https://coeai.services.ai.azure.com/openai/v1/embeddings "HTTP/1.1 200 OK"
Generating embeddings:  68%|████████████████████████████████▊               | 256/375 [00:10<00:04, 28.83it/s]2026-04-06 22:05:15,875 - INFO - HTTP Request: POST https://coeai.services.ai.azure.com/openai/v1/embeddings "HTTP/1.1 200 OK"
Generating embeddings:  85%|████████████████████████████████████████▉       | 320/375 [00:12<00:01, 27.95it/s]2026-04-06 22:05:18,166 - INFO - HTTP Request: POST https://coeai.services.ai.azure.com/openai/v1/embeddings "HTTP/1.1 200 OK"
Generating embeddings: 100%|████████████████████████████████████████████████| 375/375 [00:15<00:00, 24.95it/s]
/Users/user/FUIB/projects/research-agent/.venv/lib/python3.13/site-packages/llama_index/vector_stores/qdrant/base.py:852: UserWarning: Payload indexes have no effect in the local Qdrant. Please use server Qdrant if you need payload indexes.
  self._client.create_payload_index(
[OK] Indexed 375 nodes
[OK] Qdrant path: /Users/user/FUIB/projects/research-agent/.qdrant
[OK] Collection: knowledge
```

This command:
- loads PDF / TXT / MD files from data/
- splits them into chunks
- generates embeddings
- stores vectors in Qdrant local storage
- saves chunk metadata for BM25 search

---

# Run the Agent

Start the CLI agent:

```bash
uv run python main.py
```

Example:

```
You: Compare naive RAG, sentence-window retrieval and parent-child retrieval

→ knowledge_search("naive RAG pipeline approach")
→ knowledge_search("sentence window retrieval RAG"")
→ knowledge_search("parent child retrieval RAG")
→ web_search("naive RAG pipeline approach")
→ web_search("sentence window retrieval RAG")
→ web_search("parent child retrieval RAG")
→ read_url("https://...")
...
→ write_report("research_report.md")
```

The final report will be saved into the `output/` directory.

---

# Environment Variables

Create `.env` file and configure the following variables.

| Name                  | Description                                      | Example                                               |
| --------------------- | ------------------------------------------------ | ----------------------------------------------------- |
| OPENAI_API_KEY        | API key for chat model access                    | `sk-***`                                              |
| OPENAI_API_BASE       | Base URL for OpenAI-compatible chat API          | `https://***.com/api/v1`                              |
| OPENAI_LM_MODEL       | Chat model used by the agent                     | `gpt-5-mini`                                          |
| AZURE_API_KEY         | API key for Azure embedding and rerank endpoints | `***`                                                 |
| AZURE_EMBED_ENDPOINT  | Azure endpoint for embeddings                    | `https://***.services.ai.azure.com/openai/v1/`        |
| AZURE_EMBED_MODEL     | Embedding model name                             | `embed-v-4-0`                                         |
| AZURE_RERANK_ENDPOINT | Azure Cohere rerank endpoint                     | `https://***.services.ai.azure.com/providers/cohere/` |
| AZURE_RERANK_MODEL    | Reranker model name                              | `cohere-rerank-v4.0-pro`                              |

Example .env:
```bash
OPENAI_API_KEY=sk-***
OPENAI_API_BASE=https://***.com/api/v1
OPENAI_LM_MODEL=gpt-5-mini

AZURE_API_KEY=***
AZURE_EMBED_ENDPOINT=https://***.services.ai.azure.com/openai/v1/
AZURE_EMBED_MODEL=embed-v-4-0
AZURE_RERANK_ENDPOINT=https://***.services.ai.azure.com/providers/cohere/
AZURE_RERANK_MODEL=cohere-rerank-v4.0-pro
```

---

# Project Structure

Project structure example:


```
research-agent/
│
├── main.py
├── agent.py
├── tools.py
├── config.py
├── ingest.py
├── retriever.py
│
├── data/
│   └── *.pdf / *.txt / *.md
│
├── output/
├── qdrant_storage/         # local vector DB files (generated)
│
├── pyproject.toml
├── uv.lock
├── .env
│
├── research_agent_demo.mp4
├── research_agent_demo.png
├── research_agent_demo.gif
│
└── README.md
```

---

# How the Agent Works


The research agent follows a multi-step reasoning workflow and use both:
- web search for external and up-to-date information
- knowledge search for local ingested documents

```
User Question
      │
      ▼
Research Agent (LLM)
      │
      ├── web_search()
      ├── read_url()
      ├── knowledge_search()
      └── write_report()
```

Typical workflow:

1. Understand the research task
2. Search for relevant sources in the web or the local knowledge base
3. Retrieve relevant sources
4. Read and analyze the evidence
5. Generate a structured Markdown report
6. Save the report to file

---

# Local Knowledge Base (RAG)

The project includes a *RAG pipeline* with hybrid retrieval.

### Ingestion Pipeline (ingest.py)
- loads documents from data/
- extracts text from PDF / TXT / MD
- splits text into chunks using RecursiveCharacterTextSplitter
- generates embeddings with Azure embedding model
- stores vectors in *Qdrant*
- saves chunk metadata to disk

### Retrieval Pipeline (retriever.py)
- *semantic search* with vector similarity in Qdrant
- *BM25 search* for lexical matching
- *hybrid fusion* of semantic + BM25 results
- *reranking* using Cohere reranker model

This allows the agent to search both:
- *external sources on the web*
- *internal/local project documents*

---

# Tools

### web_search(query)

Search the web using DuckDuckGo and return relevant results.

### read_url(url)

Fetch and extract the main content from a webpage.

### knowledge_search(query)

Search the local knowledge base using hybrid retrieval:
- semantic vector search
- BM25 keyword search
- reranking

### write_report(filename, content)

Save the final Markdown research report into the `output/` directory.

---

# Example Research Task

```
Compare three RAG approaches:
- Naive RAG
- Sentence-window retrieval
- Parent-child retrieval
```

The agent will:

```
knowledge_search
web_search
read_url
analysis
write_report
```

and generate a structured Markdown report.

---

# Example Console Log

```
You: What is RAG and what retrieval approaches exist?

🔧 Tool call: knowledge_search(query="RAG retrieval approaches")
📎 Result: [3 documents found]
   - [SOURCE: rag_intro.pdf PAGE: 2 PAGE PART: 1 SCORE: 0.9821]
   - [SOURCE: hybrid_search.pdf PAGE: 5 PAGE PART: 2 SCORE: 0.9654]

🔧 Tool call: web_search(query="RAG retrieval techniques 2026")
📎 Result: Found 5 results

🔧 Tool call: read_url(url="https://example.com/advanced-rag")
📎 Result: Article content...

🔧 Tool call: write_report(filename="rag_approaches.md")
📎 Result: Report saved to output/rag_approaches.md

Agent: Report saved to output/rag_approaches.md
```

---

# Technologies
- Python
- LangChain
- OpenAI-compatible chat model API
- OpenAI-compatible embeddings model API
- Cohere embeddings
- Cohere reranker
- Qdrant
- BM25 (rank_bm25)
- DuckDuckGo Search (ddgs)
- Trafilatura
- PyPDF

---

# Author

**ai_and_ml_guru**

---

# Usage Restrictions

Use, redistribution, or modification of this software **without explicit permission from the author is forbidden**.