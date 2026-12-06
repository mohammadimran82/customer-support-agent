
from langchain_huggingface import HuggingFaceEmbeddings


def get_embedding_model():
    """Load the local Sentence Transformers embedding model."""

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )

    return embeddings


if __name__ == "__main__":

    embedding_model = get_embedding_model()

    sample_text = (
        "Customers can return eligible products "
        "within 7 days of delivery."
    )

    vector = embedding_model.embed_query(sample_text)

    print("Embedding model loaded successfully!")

    print("Vector dimensions:", len(vector))

    print("First 10 vector values:", vector[:10])
