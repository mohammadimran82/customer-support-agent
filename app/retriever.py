
from pathlib import Path

import chromadb
from langchain_chroma import Chroma

from app.embedding_generator import get_embedding_model


BASE_DIR = Path(__file__).resolve().parent.parent
VECTOR_DB_DIR = BASE_DIR / "data" / "chroma_db"

COLLECTION_NAME = "company_policies"


def get_policy_retriever():

    print("Loading embedding model...")

    embedding_model = get_embedding_model()

    print("Connecting to ChromaDB...")

    client = chromadb.PersistentClient(
        path=str(VECTOR_DB_DIR)
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    if collection.count() == 0:
        raise ValueError(
            "The company_policies collection is empty. "
            "Run app.vector_store first."
        )

    vector_store = Chroma(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_model
    )

    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 3}
    )

    return retriever


def search_policies(question):

    retriever = get_policy_retriever()

    results = retriever.invoke(question)

    print("\n========== POLICY SEARCH RESULTS ==========")

    if not results:
        print("No relevant policy information found.")
        return

    for index, document in enumerate(results, start=1):

        print(f"\nResult {index}")
        print("Source:", document.metadata.get("source"))
        print("Content:")
        print(document.page_content)

    return results


if __name__ == "__main__":

    question = input("\nEnter a customer question: ")

    search_policies(question)
