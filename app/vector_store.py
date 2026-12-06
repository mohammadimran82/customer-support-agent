
from pathlib import Path

import chromadb
from langchain_chroma import Chroma

from app.document_processor import (
    load_policy_documents,
    split_policy_documents
)
from app.embedding_generator import get_embedding_model


BASE_DIR = Path(__file__).resolve().parent.parent
VECTOR_DB_DIR = BASE_DIR / "data" / "chroma_db"

COLLECTION_NAME = "company_policies"


def create_vector_store():

    print("\nLoading policy documents...")

    documents = load_policy_documents()

    print("\nSplitting policy documents...")

    chunks = split_policy_documents(documents)

    print("\nLoading embedding model...")

    embedding_model = get_embedding_model()

    print("\nConnecting to ChromaDB...")

    VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(
        path=str(VECTOR_DB_DIR)
    )

    # Remove the previous collection before rebuilding it.
    # This prevents duplicate policy chunks on repeated runs.
    existing_collections = [
        collection.name for collection in client.list_collections()
    ]

    if COLLECTION_NAME in existing_collections:
        client.delete_collection(COLLECTION_NAME)

    vector_store = Chroma(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_model
    )

    print("\nStoring document embeddings...")

    vector_store.add_documents(chunks)

    print("\n===================================")
    print("ChromaDB vector store created!")
    print(f"Documents: {len(documents)}")
    print(f"Chunks stored: {len(chunks)}")
    print(f"Database location: {VECTOR_DB_DIR}")
    print("===================================")

    return vector_store


if __name__ == "__main__":
    create_vector_store()
