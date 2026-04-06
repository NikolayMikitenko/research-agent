"""
Hybrid retrieval module.

Combines semantic search (vector DB) + BM25 (lexical) + cross-encoder reranking.
"""

from config import Settings
from llama_index.embeddings.openai_like import OpenAILikeEmbedding
from qdrant_client import QdrantClient
from llama_index.vector_stores.qdrant import QdrantVectorStore
from qdrant_client.models import Distance
from llama_index.core import VectorStoreIndex
from llama_index.core.vector_stores.types import VectorStoreQueryMode
from llama_index.postprocessor.cohere_rerank import CohereRerank
from llama_index.core.schema import QueryBundle
from typing import Any

class HybridRetriever:
    def __init__(self):
        self.settings = Settings()

        self.embed_model = OpenAILikeEmbedding(
            model_name=self.settings.azure_embed_model,
            api_base=self.settings.azure_embed_endpoint,
            api_key=self.settings.azure_api_key.get_secret_value(),
            embed_batch_size=self.settings.embed_batch_size,
        )

        self.qdrant = QdrantClient(path=str(self.settings.qdrant_path))

        self.vector_store = QdrantVectorStore(
            client=self.qdrant,
            collection_name=self.settings.collection_name,
            enable_hybrid=True,
            fastembed_sparse_model="Qdrant/bm25",
            batch_size=self.settings.embed_batch_size,
            distance=Distance.COSINE
        )

        self.index = VectorStoreIndex.from_vector_store(
            vector_store=self.vector_store,
            embed_model=self.embed_model,
        )

        self.retriever = self.index.as_retriever(
            vector_store_query_mode=VectorStoreQueryMode.HYBRID,
            similarity_top_k=self.settings.retrieval_top_k,
            sparse_top_k=self.settings.retrieval_top_k,
        )

        self.reranker = CohereRerank(
            top_n=self.settings.rerank_top_n,
            model=self.settings.azure_rerank_model,
            api_key=self.settings.azure_api_key.get_secret_value(),
            base_url=self.settings.azure_rerank_endpoint,
        )

    def retrieve_nodes(self, query: str):
        return self.retriever.retrieve(query)

    def rerank_nodes(self, query: str, nodes):
        if not nodes:
            return []
        return self.reranker.postprocess_nodes(
            nodes,
            query_bundle=QueryBundle(query_str=query),
        )

    def search(self, query: str) -> list[dict[str, Any]]:
        nodes = self.retrieve_nodes(query)
        reranked_nodes = self.rerank_nodes(query, nodes)

        results: list[dict[str, Any]] = []
        for nws in reranked_nodes:
            node = nws.node
            metadata = node.metadata or {}

            results.append(
                {
                    "text": node.get_content(metadata_mode="none"),
                    "source": metadata.get("source")
                    or metadata.get("file_name")
                    or "unknown",
                    "page": metadata.get("page_label")
                    or metadata.get("page")
                    or None,
                    "chunk_index": metadata.get("chunk_index"),
                    "score": float(nws.score) if nws.score is not None else None,
                }
            )

        return results

    def format_output(self, results: list[dict[str, Any]]) -> str:
        if not results:
            return "No relevant documents found in the local knowledge base."

        lines = [f"[{len(results)} documents found]"]

        for item in results:
            source = item.get("source", "unknown")
            page = item.get("page")
            chunk_index = item.get("chunk_index")
            score = item.get("score")

            page_part = f", page {page}" if page else ""
            chunk_part = f", part {chunk_index}" if chunk_index else ""
            score_part = f", score={score:.4f}" if score is not None else ""

            snippet = (item.get("text") or "")

            lines.append(
                f"- [SOURCE: {source} PAGE: {page_part} PAGE PART: {chunk_part} SCORE: {score_part}] {snippet}"
            )

        return "\n".join(lines)

    def info_output(self, results: list[dict[str, Any]]) -> str:

        lines = [f"Found {len(results)} chunks in local knowledge database"]

        for item in results:
            source = item.get("source", "unknown")
            page = item.get("page")
            chunk_index = item.get("chunk_index")
            score = item.get("score")

            page_part = f" PAGE: {page}" if page else ""
            chunk_part = f" PART: {chunk_index}" if chunk_index else ""
            score_part = f" SCORE: {score:.4f}" if score is not None else ""

            lines.append(f"- [SOURCE: {source}{page_part}{chunk_part}{score_part}]")

        return "\n".join(lines)

def get_retriever() -> HybridRetriever:
    return HybridRetriever()