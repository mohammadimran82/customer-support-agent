
import os

from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

from app.agent_tools import SUPPORT_TOOLS
from app.retriever import get_policy_retriever


# ==========================================
# 1. OLLAMA MODEL CONFIGURATION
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
# 2. COMPANY POLICY SEARCH TOOL
# ==========================================

@tool
def search_company_policies(question: str) -> str:
    """
    Search company policies for information about
    shipping, delivery, returns, refunds, damaged
    products, cancellations and customer support.
    """

    retriever = get_policy_retriever()

    documents = retriever.invoke(question)

    if not documents:
        return "No relevant company policy information found."

    results = []

    for document in documents:

        source = document.metadata.get(
            "source",
            "Unknown"
        )

        results.append(
            f"Source: {source}\n"
            f"Policy: {document.page_content}"
        )

    return "\n\n".join(results)


# ==========================================
# 3. REGISTER ALL TOOLS
# ==========================================

ALL_TOOLS = SUPPORT_TOOLS + [
    search_company_policies
]


# ==========================================
# 4. AGENT INSTRUCTIONS
# ==========================================

SYSTEM_PROMPT = """
You are DemoMart's intelligent customer support agent.

Your responsibility is to help customers with
e-commerce-related questions.

AVAILABLE TOOLS:

1. track_order:
   Retrieve order details using an order ID.

2. create_support_ticket:
   Create a support ticket using customer ID,
   issue description and optional order ID.

3. escalate_to_human:
   Escalate an existing support ticket to a
   human support representative.

4. search_company_policies:
   Retrieve information from official company policies.

IMPORTANT RULES:

1. Always communicate politely and professionally.

2. Use the policy search tool for questions about
   shipping, delivery, refunds, returns and cancellations.

3. Use order tracking when the customer provides
   an order ID and asks about their order.

4. Never invent customer IDs, order IDs, tracking
   numbers, refund dates or delivery information.

5. If an order ID is missing, ask the customer for it.

6. Create a ticket only when the customer requests
   support or the issue requires a support ticket.

7. Never create a ticket without the required customer ID.
   Ask for missing information first.

8. Escalate only when the customer requests human support
   or the issue requires escalation.

9. Never claim a tool action succeeded unless the tool
   actually confirms success.

10. If company policies do not contain an answer,
    clearly tell the customer.

11. Never invent company policies.

12. Keep answers clear, concise and helpful.
"""


# ==========================================
# 5. CONVERSATION MEMORY
# ==========================================

memory = MemorySaver()


# ==========================================
# 6. CREATE LANGGRAPH AGENT
# ==========================================

def create_support_agent():

    agent = create_react_agent(
        model=llm,
        tools=ALL_TOOLS,
        prompt=SYSTEM_PROMPT,
        checkpointer=memory
    )

    return agent


# Create the agent once.
support_agent = create_support_agent()


# ==========================================
# 7. CHAT FUNCTION
# ==========================================

def chat_with_agent(
    message: str,
    thread_id: str = "customer-001"
):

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

    return result["messages"][-1].content


# ==========================================
# 8. TERMINAL CHAT INTERFACE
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

        except Exception as error:

            print("\nAgent error:")
            print(error)
