
import os
import re
import logging

from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

from app.agent_tools import SUPPORT_TOOLS
from app.retriever import get_policy_retriever


# ==========================================
# 1. LOGGING CONFIGURATION
# ==========================================

logger = logging.getLogger(__name__)


# ==========================================
# 2. OLLAMA MODEL CONFIGURATION
# ==========================================

llm = ChatOllama(
    base_url=os.getenv(
        "OLLAMA_BASE_URL",
        "http://ollama:11434"
    ),
    model=os.getenv(
        "OLLAMA_MODEL",
        "llama3.2:3b"
    ),
    temperature=0
)


# ==========================================
# 3. COMPANY POLICY SEARCH TOOL
# ==========================================

@tool
def search_company_policies(question: str) -> str:
    """
    Search DemoMart company policies about shipping,
    returns, refunds, damaged products and cancellations.
    """

    try:
        retriever = get_policy_retriever()

        documents = retriever.invoke(question)

        if not documents:
            return "No relevant company policy information was found."

        results = []

        for document in documents:

            source = os.path.basename(
                document.metadata.get("source", "Unknown")
            )

            results.append(
                f"Source: {source}\n"
                f"Policy Information:\n{document.page_content}"
            )

        return "\n\n".join(results)

    except Exception:
        logger.exception(
            "Company policy search failed"
        )

        return (
            "I am unable to search company policies right now. "
            "Please try again later."
        )


# ==========================================
# 4. COMBINE ALL AGENT TOOLS
# ==========================================

ALL_TOOLS = SUPPORT_TOOLS + [
    search_company_policies
]


# ==========================================
# 5. AGENT SYSTEM PROMPT
# ==========================================

SYSTEM_PROMPT = """
You are DemoMart's intelligent customer support assistant.

Your job is to help customers with:

1. Order tracking
2. Shipping and delivery
3. Returns and refunds
4. Damaged and defective products
5. Order cancellation
6. Support ticket creation
7. Human support escalation

IMPORTANT INSTRUCTIONS:

- Always be polite, professional and helpful.
- Give clear and simple answers.
- Use the search_company_policies tool for company policy questions.
- Use the track_order tool when a customer provides an order ID.
- Never invent order details, tracking numbers or customer information.
- If the customer does not provide an order ID, ask for it.
- Create support tickets only when the customer requests or requires one.
- Never create a ticket without a valid customer ID.
- Escalate tickets only when requested or required.
- Never claim that an action was successful unless the tool confirms it.
- If you cannot answer a question, explain that clearly.
- Do not invent company policies.
- If a policy is not available, tell the customer that you cannot confirm it.

You are representing DemoMart.
Make every customer interaction friendly and professional.
"""


# ==========================================
# 6. AGENT MEMORY
# ==========================================

memory = MemorySaver()


# ==========================================
# 7. CREATE LANGGRAPH AGENT
# ==========================================

def create_support_agent():

    agent = create_react_agent(
        model=llm,
        tools=ALL_TOOLS,
        prompt=SYSTEM_PROMPT,
        checkpointer=memory
    )

    return agent


support_agent = create_support_agent()


# ==========================================
# 8. CUSTOMER CHAT FUNCTION
# ==========================================

def chat_with_agent(
    message: str,
    thread_id: str = "customer-001"
):

    # Normalize greeting text

    clean_message = re.sub(
        r"[^\w\s]",
        "",
        message.lower()
    ).strip()

    greetings = [
        "hi",
        "hello",
        "hey",
        "hi there",
        "hello there",
        "hey there",
        "good morning",
        "good afternoon",
        "good evening"
    ]

    # Handle greetings directly

    if clean_message in greetings:

        return (
            "Hello! 👋 Welcome to DemoMart Customer Support.\n\n"
            "Yes, I'm here to help you! How can I assist you today?\n\n"
            "You can ask me about:\n"
            "- Order tracking\n"
            "- Returns and refunds\n"
            "- Damaged products\n"
            "- Order cancellation"
        )

    # Send normal questions to LangGraph

    try:

        result = support_agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": message
                    }
                ]
            },
            config={
                "configurable": {
                    "thread_id": thread_id
                }
            }
        )

        messages = result.get("messages", [])

        if not messages:
            raise RuntimeError(
                "LangGraph returned an empty response."
            )

        return messages[-1].content

    except Exception:

        logger.exception(
            "LangGraph execution failed for thread_id=%s",
            thread_id
        )

        raise


# ==========================================
# 9. TERMINAL CHAT INTERFACE
# ==========================================

if __name__ == "__main__":

    print("\n======================================")
    print(" DEMOMART LANGGRAPH SUPPORT AGENT")
    print("======================================")

    print("Type 'exit' to stop the conversation.")

    customer_thread = "demo-customer-001"

    while True:

        message = input("\nCustomer: ").strip()

        if message.lower() == "exit":
            print("\nSupport agent stopped.")
            break

        if not message:
            print("Please enter a message.")
            continue

        try:

            response = chat_with_agent(
                message,
                thread_id=customer_thread
            )

            print("\nAI Support Agent:")
            print(response)

        except Exception:

            logger.exception(
                "Terminal chat request failed"
            )

            print(
                "\nAI Support Agent: "
                "Sorry, something went wrong. Please try again later."
            )
