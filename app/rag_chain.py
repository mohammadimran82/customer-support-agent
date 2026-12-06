
import os

from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.retriever import get_policy_retriever


# Ollama configuration
OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://ollama:11434"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "llama3.2:3b"
)


# Initialize the language model
llm = ChatOllama(
    base_url=OLLAMA_BASE_URL,
    model=OLLAMA_MODEL,
    temperature=0
)


# Instructions for the AI
prompt = PromptTemplate.from_template("""
You are a professional customer support assistant
for DemoMart, an e-commerce company.

Answer the customer's question using ONLY the
company policy information provided below.

Company Policy Information:
{context}

Customer Question:
{question}

Instructions:
1. Give a clear and helpful answer.
2. Follow the company policies strictly.
3. Do not invent policies or information.
4. If the policy information does not contain
   the answer, clearly say that you cannot find
   the relevant information in the company policies.
5. Do not make up refund dates, delivery dates,
   or eligibility conditions.
6. Use simple and polite language.

Answer:
""")


def get_rag_chain():

    retriever = get_policy_retriever()

    def answer_question(question):

        # Retrieve relevant policy documents
        documents = retriever.invoke(question)

        if not documents:
            return {
                "answer": (
                    "I could not find relevant information "
                    "in the company policies."
                ),
                "sources": []
            }

        # Combine retrieved policy chunks
        context = "\n\n".join(
            document.page_content
            for document in documents
        )

        # Create the RAG chain
        chain = prompt | llm | StrOutputParser()

        # Generate the answer
        answer = chain.invoke({
            "context": context,
            "question": question
        })

        # Collect source filenames
        sources = list(dict.fromkeys(
            document.metadata.get("source", "Unknown")
            for document in documents
        ))

        return {
            "answer": answer,
            "sources": sources
        }

    return answer_question


if __name__ == "__main__":

    print("\n===================================")
    print(" DEMOMART CUSTOMER SUPPORT RAG")
    print("===================================")

    answer_question = get_rag_chain()

    while True:

        question = input(
            "\nEnter your question (or type 'exit'): "
        )

        if question.lower().strip() == "exit":
            print("Exiting RAG system...")
            break

        if not question.strip():
            print("Please enter a question.")
            continue

        try:
            result = answer_question(question)

            print("\n========== AI ANSWER ==========")
            print(result["answer"])

            print("\n========== POLICY SOURCES ==========")

            for source in result["sources"]:
                print(source)

        except Exception as error:
            print("\nError while generating answer:")
            print(error)
