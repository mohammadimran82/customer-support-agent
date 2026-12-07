
import os
import uuid

import requests
import pandas as pd
import streamlit as st


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="DemoMart Customer Support",
    page_icon="🤖",
    layout="wide"
)


# ==========================================
# 2. API CONFIGURATION
# ==========================================

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://localhost:8000"
)


# ==========================================
# 3. SESSION STATE
# ==========================================

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None


# ==========================================
# 4. API HELPER FUNCTION
# ==========================================

def get_api_data(endpoint):

    try:

        response = requests.get(
            f"{API_BASE_URL}{endpoint}",
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:

        st.error(f"Could not connect to API: {error}")

        return []


# ==========================================
# 5. MAIN HEADER
# ==========================================

st.title("🤖 DemoMart Customer Support")

st.caption(
    "AI-powered customer service using LangGraph, RAG and Ollama"
)


# ==========================================
# 6. SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose a section",
    [
        "Customer Chat",
        "Admin Dashboard"
    ]
)


# ==========================================
# 7. CUSTOMER CHAT PAGE
# ==========================================

if page == "Customer Chat":

    st.header("Customer Support Chat")

    st.write(
        "Ask me about your orders, returns, refunds, "
        "shipping or damaged products."
    )

    # --------------------------------------
    # Display previous conversation messages
    # --------------------------------------

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    # --------------------------------------
    # Four common question options
    # --------------------------------------

    st.write("### How can I help you today?")

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "📦 Track my order",
            use_container_width=True
        ):

            st.session_state.pending_prompt = (
                "I want to track my order."
            )

        if st.button(
            "📦 Report damaged product",
            use_container_width=True
        ):

            st.session_state.pending_prompt = (
                "I received a damaged product. What should I do?"
            )

    with col2:

        if st.button(
            "💰 Returns and Refunds",
            use_container_width=True
        ):

            st.session_state.pending_prompt = (
                "Explain your return and refund policy."
            )

        if st.button(
            "❌ Cancel my order",
            use_container_width=True
        ):

            st.session_state.pending_prompt = (
                "I want to cancel my order."
            )

    # --------------------------------------
    # Start new conversation
    # --------------------------------------

    if st.button("🔄 Start New Conversation"):

        st.session_state.session_id = str(uuid.uuid4())

        st.session_state.messages = []

        st.session_state.pending_prompt = None

        st.rerun()

    # --------------------------------------
    # Customer message input
    # --------------------------------------

    user_input = st.chat_input(
        "How can I help you today?"
    )

    # Check whether a suggestion button was clicked
    if st.session_state.pending_prompt:

        user_input = st.session_state.pending_prompt

        st.session_state.pending_prompt = None

    # --------------------------------------
    # Send message to FastAPI
    # --------------------------------------

    if user_input:

        # Save customer message
        st.session_state.messages.append(
            {
                "role": "user",
                "content": user_input
            }
        )

        with st.spinner("DemoMart AI is thinking..."):

            try:

                response = requests.post(
                    f"{API_BASE_URL}/api/chat",

                    json={
                        "message": user_input,
                        "session_id": st.session_state.session_id
                    },

                    timeout=180
                )

                response.raise_for_status()

                answer = response.json()["response"]

            except requests.RequestException as error:

                answer = (
                    "Sorry, I could not connect to the "
                    f"support service. Details: {error}"
                )

            except (KeyError, ValueError):

                answer = (
                    "Sorry, the support service returned "
                    "an unexpected response."
                )

        # Save AI response
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer
            }
        )

        # Refresh chat to display latest response
        st.rerun()


# ==========================================
# 8. ADMIN DASHBOARD
# ==========================================

elif page == "Admin Dashboard":

    st.header("📊 Admin Dashboard")

    st.write(
        "Monitor customers, orders and support tickets."
    )

    # --------------------------------------
    # Fetch database information
    # --------------------------------------

    customers = get_api_data("/api/customers")

    orders = get_api_data("/api/orders")

    tickets = get_api_data("/api/tickets")

    # --------------------------------------
    # Dashboard metrics
    # --------------------------------------

    open_tickets = sum(
        1 for ticket in tickets
        if ticket.get("status", "").lower() == "open"
    )

    escalated_tickets = sum(
        1 for ticket in tickets
        if ticket.get("status", "").lower() == "escalated"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Customers",
        len(customers)
    )

    col2.metric(
        "Total Orders",
        len(orders)
    )

    col3.metric(
        "Total Tickets",
        len(tickets)
    )

    col4.metric(
        "Open Tickets",
        open_tickets
    )

    st.metric(
        "Escalated Tickets",
        escalated_tickets
    )

    st.divider()

    # --------------------------------------
    # Customer information
    # --------------------------------------

    st.subheader("👥 Customers")

    if customers:

        st.dataframe(
            pd.DataFrame(customers),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No customer records found.")

    # --------------------------------------
    # Order information
    # --------------------------------------

    st.subheader("📦 Orders")

    if orders:

        st.dataframe(
            pd.DataFrame(orders),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No order records found.")

    # --------------------------------------
    # Support ticket information
    # --------------------------------------

    st.subheader("🎫 Support Tickets")

    if tickets:

        st.dataframe(
            pd.DataFrame(tickets),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No support tickets found.")

    # --------------------------------------
    # Refresh dashboard
    # --------------------------------------

    if st.button("🔄 Refresh Dashboard"):

        st.rerun()
