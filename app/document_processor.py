
from pathlib import Path

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
POLICY_DIR = BASE_DIR / "data" / "policies"


def load_policy_documents():
    """Load all TXT policy documents."""

    if not POLICY_DIR.exists():
        raise FileNotFoundError(
            f"Policy directory not found: {POLICY_DIR}"
        )

    loader = DirectoryLoader(
        str(POLICY_DIR),
        glob="*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
        show_progress=True
    )

    documents = loader.load()

    if not documents:
        raise ValueError("No policy documents found.")

    print(f"\nDocuments loaded: {len(documents)}")

    for document in documents:
        print(f"Loaded: {document.metadata.get('source')}")

    return documents


def split_policy_documents(documents):
    """Split policy documents into smaller chunks."""

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks = text_splitter.split_documents(documents)

    print(f"\nTotal chunks created: {len(chunks)}")

    for index, chunk in enumerate(chunks[:5]):
        print(f"\nChunk {index + 1}:")
        print(chunk.page_content[:200])
        print("Metadata:", chunk.metadata)

    return chunks


if __name__ == "__main__":

    documents = load_policy_documents()

    chunks = split_policy_documents(documents)

    print("\nDocument loading and chunking completed!")
