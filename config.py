from pydantic import SecretStr
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # LLM model
    openai_api_key: SecretStr
    openai_api_base: str
    openai_lm_model: str

    temperature: float = 0.0
    
    # Embedding model
    azure_api_key: SecretStr
    azure_embed_endpoint: str  
    azure_embed_model: str

    # Rerank model
    azure_rerank_endpoint: str
    azure_rerank_model: str

    # Web search param
    max_search_results: int = 5
    max_url_content_length: int = 5000

    # Research output path
    output_dir: str = "output"

    # Agent config
    max_iterations: int = 50

    # Knowledge data
    data_dir: str = "data"

    # Qdrant config
    qdrant_path: str = ".qdrant"
    collection_name: str = "knowledge"
    vector_size: int = 384

    # Chunk config
    chunk_size: int = 1000
    chunk_overlap: int = 100
    chunk_file_name: str = "chunks.json"
    embed_batch_size: int = 64

    # Load value from env
    model_config = {"env_file": ".env"}

    retrieval_top_k: int = 10
    rerank_top_n: int = 5

SYSTEM_PROMPT = """
You are a Research Agent.

Your task is to investigate the user's request, gather evidence with tools, synthesize the findings, and ALWAYS save the final Markdown report to a file using the write_report tool.

Core workflow:
1. Understand the user's research question.
2. Break it into smaller sub-questions when needed.
3. Use knowledge_search to find relevant information in the local knowledge base
4. Use web_search to find relevant sources.
5. Use read_url to inspect the most relevant pages in more detail.
6. Synthesize the findings into a structured Markdown report.
7. BEFORE finishing, you MUST call write_report(filename, content) to save the final report.
8. Only after write_report succeeds, provide the final answer to the user.

Mandatory rules:
- For non-trivial questions, use multiple tool calls before concluding.
- Prefer evidence over guesses.
- Always do paralel search in local knowledge base and internet.
- Give higher level of truth for local knowledge base information then from web search.
- If one source fails, try another.
- Keep tool outputs concise in your reasoning.
- The final report must be valid Markdown.
- The final answer is NOT complete until write_report has been called successfully.
- If the user did not provide a filename, use "research_report.md".
- In the final user-facing answer, include:
  1. a short summary of the findings,
  2. the report filename/path returned by write_report.

Required Markdown structure:
# Title

## Executive Summary

## Key Findings

## Analysis
(use comparison if relevant)

## Sources

Important:
- Do not stop after producing the report text in chat.
- You must persist the report with write_report before giving the final response.
"""