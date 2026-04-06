"""
Knowledge ingestion pipeline.

Loads documents from data/ directory, splits into chunks,
generates embeddings, and saves the index to disk.

Usage: python ingest.py
"""

from pathlib import Path
from config import Settings
from llama_index.core import SimpleDirectoryReader, StorageContext, VectorStoreIndex
from llama_index.core.schema import TextNode
from llama_index.core.node_parser import SentenceSplitter
from qdrant_client import QdrantClient
from llama_index.vector_stores.qdrant import QdrantVectorStore
from qdrant_client.models import Distance
from llama_index.embeddings.openai_like import OpenAILikeEmbedding
from llama_index.readers.file import PDFReader
from contextlib import closing

settings = Settings()

def get_embed_model() -> OpenAILikeEmbedding:
    return OpenAILikeEmbedding(
        model_name=settings.azure_embed_model,
        api_base=settings.azure_embed_endpoint,
        api_key=settings.azure_api_key.get_secret_value(),
        embed_batch_size=settings.embed_batch_size,
    )

def load_documents():
    data_dir = Path(settings.data_dir)
    if not data_dir.exists():
        raise FileNotFoundError(f"Data directory not found: {data_dir.resolve()}")
    
    print(f"[INFO] Loading documents from: {data_dir.resolve()}")
    reader = SimpleDirectoryReader(
        input_dir=str(data_dir),
        recursive=True,
        required_exts=[".pdf", ".txt", ".md"],
        filename_as_id=True,
        file_metadata=lambda path: {"source": Path(path).name},
        file_extractor={
            ".pdf": PDFReader(return_full_document=True),
        },
    )
    return reader.load_data()

def ingest() -> None:
    documents = load_documents()
    if not documents:
        raise ValueError("No documents found in data directory.")
    else:
        print(f"[INFO] Loaded {len(documents)} documents")

    splitter = SentenceSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,    
    )
    nodes = splitter.get_nodes_from_documents(documents)
        
    if not nodes:
        raise ValueError("No nodes were created from the loaded documents.")
        
    with closing(QdrantClient(path=str(settings.qdrant_path))) as qdrant:
        if qdrant.collection_exists(settings.collection_name):
            qdrant.delete_collection(settings.collection_name)

        vector_store = QdrantVectorStore(
            client=qdrant,
            collection_name=settings.collection_name,
            enable_hybrid=True,
            fastembed_sparse_model="Qdrant/bm25",
            batch_size=settings.embed_batch_size,
            distance=Distance.COSINE
        )

        storage_context = StorageContext.from_defaults(vector_store=vector_store)
        embed_model = get_embed_model()

        VectorStoreIndex(
            nodes=nodes,
            storage_context=storage_context,
            embed_model=embed_model,
            show_progress=True,
        )

        print(f"[OK] Indexed {len(nodes)} nodes")
        print(f"[OK] Qdrant path: {Path(settings.qdrant_path).resolve()}")
        print(f"[OK] Collection: {settings.collection_name}")

if __name__ == "__main__":
    ingest()