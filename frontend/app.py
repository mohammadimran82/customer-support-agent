
import os
import uuid

import requests
import pandas as pd
import streamlit as st
import folium
from streamlit_folium import st_folium


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="DemoMart | AI Support",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


# =====================================================
# 2. SESSION STATE
# =====================================================

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

if "selected_order" not in st.session_state:
    st.session_state.selected_order = None


# =====================================================
# 3. CUSTOM CSS
# =====================================================

st.markdown("""
<style>
:root {
    --dm-ink: #182230;
    --dm-muted: #536176;
    --dm-border: #e3e8f0;
    --dm-primary: #4f46e5;
}
html, body, [class*="css"] {
    font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
}
.stApp { background: #f4f6fb !important; color: var(--dm-ink) !important; }
.main .block-container { max-width: 1320px; padding-top: 2rem; padding-bottom: 5rem; }
.stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] li,
.stApp label, .stApp [data-testid="stCaptionContainer"] {
    color: var(--dm-muted);
    line-height: 1.65;
}
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp [data-testid="stMarkdownContainer"] strong { color: var(--dm-ink) !important; }
#MainMenu, footer { visibility: hidden; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] {
    background: #fff !important;
    border-right: 1px solid var(--dm-border);
}
[data-testid="stSidebar"] * { color: #344054; }
.brand { font-size: 29px; font-weight: 850; letter-spacing: -1.3px; color: #182230 !important; }
.brand span { color: var(--dm-primary) !important; }
.brand-subtitle {
    font-size: 10px; font-weight: 700; letter-spacing: 1.2px;
    color: #667085 !important; margin: 3px 0 25px;
}
.main-heading {
    font-size: clamp(29px, 3vw, 36px); line-height: 1.2;
    font-weight: 800; letter-spacing: -1px; color: #182230 !important;
    margin-bottom: 9px;
}
.main-subheading { font-size: 15px; color: #5b6678 !important; margin-bottom: 27px; }
.section-title { font-size: 21px; font-weight: 780; color: #182230 !important; margin: 26px 0 16px; }
.welcome-card {
    background: #fff; border: 1px solid var(--dm-border); border-radius: 18px;
    padding: 30px; margin: 15px 0 25px; box-shadow: 0 8px 28px rgba(20,32,55,.055);
}
.welcome-icon { display: inline-block; background: #eef2ff; color: #4338ca !important;
    padding: 12px 16px; border-radius: 13px; font-size: 25px; margin-bottom: 15px; }
.welcome-title { font-size: 25px; font-weight: 780; color: #182230 !important; }
.welcome-text { font-size: 15px; line-height: 1.75; color: #536176 !important; }
.stButton > button {
    background: #fff !important; color: #273449 !important;
    border: 1px solid #d8dfeb !important; border-radius: 12px !important;
    min-height: 46px; font-weight: 650;
}
.stButton > button:hover {
    background: #eef2ff !important; border-color: #a5b4fc !important; color: #3730a3 !important;
}
.stTextInput input, .stNumberInput input, .stTextArea textarea,
[data-testid="stChatInput"] textarea {
    color: #182230 !important; background: #fff !important;
    border: 1px solid #d8dfeb !important; border-radius: 10px !important;
}
.stTextInput input::placeholder, [data-testid="stChatInput"] textarea::placeholder { color: #8792a5 !important; }
[data-testid="stChatMessage"] {
    background: #fff !important; border: 1px solid var(--dm-border);
    border-radius: 15px; padding: 16px 18px; margin-bottom: 13px;
    box-shadow: 0 3px 12px rgba(20,32,55,.035);
}
[data-testid="stChatMessage"] p { color: #344054 !important; line-height: 1.75; }
[data-testid="stMetric"] {
    background: #fff !important; border: 1px solid var(--dm-border);
    border-radius: 15px; padding: 18px 20px; box-shadow: 0 4px 16px rgba(20,32,55,.035);
}
[data-testid="stMetricLabel"] { color: #536176 !important; }
[data-testid="stMetricValue"] { color: #182230 !important; font-weight: 780; }
[data-testid="stDataFrame"] { border: 1px solid var(--dm-border); border-radius: 12px; overflow: hidden; }
.journey-card {
    min-height: 132px; box-sizing: border-box; padding: 20px 21px;
    border-radius: 15px; border: 1px solid rgba(255,255,255,.12);
    box-shadow: 0 7px 20px rgba(20,32,55,.09);
}
.journey-card .journey-label {
    display: block; font-size: 12px; line-height: 1.4; font-weight: 750;
    letter-spacing: .8px; text-transform: uppercase;
    color: #e7edf7 !important; margin-bottom: 13px;
}
.journey-card .journey-value {
    display: block; font-size: 19px; line-height: 1.45;
    font-weight: 750; color: #fff !important; overflow-wrap: anywhere;
}
.journey-card .journey-detail {
    display: block; font-size: 14px; line-height: 1.5;
    font-weight: 500; color: #f0f4fa !important; margin-top: 7px;
}
.journey-booking { background: #243b63; }
.journey-warehouse { background: #59451f; }
.journey-destination { background: #14533f; }
[data-testid="stAlert"] p,
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] { color: #263449 !important; }
.app-footer { text-align: center; color: #8490a3 !important; font-size: 12px; padding: 30px 0 10px; }
</style>
""", unsafe_allow_html=True)


# =====================================================
# 4. API HELPERS
# =====================================================

def get_api_data(endpoint):
    try:
        response = requests.get(
            f"{API_BASE_URL}{endpoint}",
            timeout=30
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(f"Unable to retrieve data: {error}")
        return []


def post_api_data(endpoint, payload):
    try:
        response = requests.post(
            f"{API_BASE_URL}{endpoint}",
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        return response.json()

    except requests.HTTPError:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text

        st.error(f"Request failed: {detail}")
        return None

    except requests.RequestException as error:
        st.error(f"Unable to connect to the API: {error}")
        return None


def format_rupees(amount):
    return f"₹{float(amount or 0):,.2f}"


# =====================================================
# 5. CHAT FUNCTION
# =====================================================

def send_message(user_input):

    if not user_input or not user_input.strip():
        return

    user_input = user_input.strip()

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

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

    except requests.RequestException:
        answer = (
            "Sorry, I couldn't connect to the support service. "
            "Please try again in a moment."
        )

    except (KeyError, ValueError):
        answer = "Sorry, the support service returned an unexpected response."

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })


# =====================================================
# 6. INTERACTIVE DELIVERY MAP
# =====================================================

def show_delivery_map(order):

    locations = [
        {
            "name": "Booking Location",
            "city": order.get("booking_city"),
            "lat": order.get("booking_latitude"),
            "lon": order.get("booking_longitude"),
            "color": "blue"
        },
        {
            "name": "Warehouse",
            "city": order.get("warehouse_city"),
            "lat": order.get("warehouse_latitude"),
            "lon": order.get("warehouse_longitude"),
            "color": "orange"
        },
        {
            "name": "Customer Destination",
            "city": order.get("destination_city"),
            "lat": order.get("destination_latitude"),
            "lon": order.get("destination_longitude"),
            "color": "green"
        }
    ]

    valid_locations = [
        item for item in locations
        if item["lat"] is not None and item["lon"] is not None
    ]

    if len(valid_locations) < 2:
        st.warning("Delivery location coordinates are not available yet.")
        return

    center_lat = sum(x["lat"] for x in valid_locations) / len(valid_locations)
    center_lon = sum(x["lon"] for x in valid_locations) / len(valid_locations)

    delivery_map = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=5,
        control_scale=True
    )

    route_points = []

    for location in valid_locations:

        coordinates = [location["lat"], location["lon"]]
        route_points.append(coordinates)

        folium.Marker(
            location=coordinates,
            tooltip=location["name"],
            popup=(
                f"<b>{location['name']}</b><br>"
                f"{location['city'] or 'Unknown city'}"
            ),
            icon=folium.Icon(color=location["color"], icon="map-marker")
        ).add_to(delivery_map)

    folium.PolyLine(
        route_points,
        color="blue",
        weight=4,
        opacity=0.75,
        tooltip="Illustrative delivery route"
    ).add_to(delivery_map)

    st_folium(
        delivery_map,
        use_container_width=True,
        height=450,
        key=f"delivery_map_{order.get('order_id')}"
    )

    st.caption(
        "DemoMart simulated delivery map. The line illustrates the "
        "delivery sequence; it is not live GPS or road navigation."
    )


# =====================================================
# 7. ORDER TRACKING PAGE
# =====================================================

def order_tracking_page():

    st.markdown(
        '<div class="main-heading">Order Tracking</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="main-subheading">'
        'View delivery locations, delivery partner and order pricing.'
        '</div>',
        unsafe_allow_html=True
    )

    order_id = st.number_input(
        "Enter your Order ID",
        min_value=1,
        step=1,
        value=1
    )

    if st.button("Track Order", use_container_width=True):

        order = get_api_data(f"/api/orders/{int(order_id)}")

        if isinstance(order, dict) and order.get("order_id"):
            st.session_state.selected_order = order
        else:
            st.session_state.selected_order = None
            st.error("Order not found. Please check your Order ID.")

    order = st.session_state.selected_order

    if not order:
        st.info("Enter an order ID and select Track Order to view its details.")
        return

    st.divider()

    st.markdown(
        f"### Order #{order.get('order_id')} — {order.get('product_name')}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Order Status", order.get("status", "Unknown"))
    col2.metric("Delivery Partner", order.get("delivery_partner") or "Not assigned")
    col3.metric(
        "Estimated Delivery",
        order.get("estimated_delivery_date") or "Not available"
    )

    st.markdown(
        '<div class="section-title">📍 Delivery Journey</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    booking_city = order.get("booking_city") or "Not available"
    warehouse_name = order.get("warehouse_name") or "Not assigned"
    warehouse_city = order.get("warehouse_city") or "City not available"
    destination_city = order.get("destination_city") or "Not available"

    with col1:
        st.markdown(
            f"""
            <div class="journey-card journey-booking">
                <span class="journey-label">📍 Booking Location</span>
                <span class="journey-value">{booking_city}</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="journey-card journey-warehouse">
                <span class="journey-label">🏬 Warehouse</span>
                <span class="journey-value">{warehouse_name}</span>
                <span class="journey-detail">{warehouse_city}</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f"""
            <div class="journey-card journey-destination">
                <span class="journey-label">🏁 Destination</span>
                <span class="journey-value">{destination_city}</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    show_delivery_map(order)

    st.divider()

    # Pricing

    st.markdown(
        '<div class="section-title">💰 Order Price Breakdown</div>',
        unsafe_allow_html=True
    )

    product_price = float(order.get("price") or 0)
    delivery_charge = float(order.get("delivery_charge") or 0)
    discount = float(order.get("discount_amount") or 0)
    final_amount = float(
        order.get("final_amount")
        if order.get("final_amount") is not None
        else product_price + delivery_charge - discount
    )

    price_col1, price_col2 = st.columns(2)

    with price_col1:
        st.write("Product Price")
        st.write("Delivery Charges")
        st.write("Coupon Discount")
        st.divider()
        st.markdown("**Final Amount**")

    with price_col2:
        st.write(format_rupees(product_price))
        st.write(format_rupees(delivery_charge))
        st.write(f"- {format_rupees(discount)}")
        st.divider()
        st.markdown(f"### {format_rupees(final_amount)}")

    st.markdown(
        '<div class="section-title">🎟️ Apply Coupon</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Use DEMO20 to receive 20% off the product price. "
        "Delivery charges are not discounted."
    )

    coupon_code = st.text_input(
        "Coupon Code",
        placeholder="Enter DEMO20",
        key=f"coupon_{order.get('order_id')}"
    )

    if st.button("Apply Coupon", use_container_width=True):

        if not coupon_code.strip():
            st.warning("Please enter a coupon code.")
        else:
            result = post_api_data(
                f"/api/orders/{order['order_id']}/apply-coupon",
                {"coupon_code": coupon_code.strip()}
            )

            if result:
                st.success(result.get("message", "Coupon applied successfully."))

                updated_order = result.get("order")

                if updated_order:
                    st.session_state.selected_order = updated_order

                st.rerun()

    if order.get("coupon_code"):
        st.success(
            f"Applied coupon: {order['coupon_code']} "
            f"({order.get('discount_percentage', 0)}% discount)"
        )


# =====================================================
# 8. SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown(
        '<div class="brand">Demo<span>Mart.</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand-subtitle">'
        'INTELLIGENT CUSTOMER EXPERIENCE'
        '</div>',
        unsafe_allow_html=True
    )

    st.success("AI Support Available")

    st.divider()

    st.markdown("**WORKSPACE**")

    page = st.radio(
        "Navigation",
        [
            "Customer Chat",
            "Order Tracking",
            "Admin Dashboard"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    if st.button("＋  New Conversation", use_container_width=True):

        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.session_state.pending_prompt = None

        st.rerun()

    st.caption(
        "Your conversation is maintained during this session."
    )

    st.divider()

    st.caption("POWERED BY")
    st.markdown("**LangGraph · RAG · Ollama**")


# =====================================================
# 9. CUSTOMER CHAT
# =====================================================

if page == "Customer Chat":

    st.markdown(
        '<div class="main-heading">Customer Support</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="main-subheading">'
        'A smarter way to get help with your orders and purchases.'
        '</div>',
        unsafe_allow_html=True
    )

    if not st.session_state.messages:

        st.markdown(
            '<div class="welcome-card">'
            '<div class="welcome-icon">✦</div>'
            '<div class="welcome-title">'
            'Hello! How can we help you?'
            '</div>'
            '<div class="welcome-text">'
            'Welcome to DemoMart. Our AI assistant is ready to help '
            'with orders, returns, refunds and more. '
            'Choose a topic below or type your question.'
            '</div>'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown("### Quick assistance")

        col1, col2 = st.columns(2)

        with col1:

            if st.button("📦 Track my order", use_container_width=True):
                st.session_state.pending_prompt = "I want to track my order."

            if st.button("📦 Report damaged product", use_container_width=True):
                st.session_state.pending_prompt = (
                    "I received a damaged product. What should I do?"
                )

        with col2:

            if st.button("↩️ Returns and Refunds", use_container_width=True):
                st.session_state.pending_prompt = (
                    "Explain your return and refund policy."
                )

            if st.button("✕ Cancel my order", use_container_width=True):
                st.session_state.pending_prompt = "I want to cancel my order."

    else:

        st.markdown("### Your conversation")

        for message in st.session_state.messages:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    user_input = st.chat_input("Type your message here...")

    if st.session_state.pending_prompt:
        user_input = st.session_state.pending_prompt
        st.session_state.pending_prompt = None

    if user_input:

        with st.spinner("Preparing your response..."):
            send_message(user_input)

        st.rerun()

    st.markdown(
        '<div class="app-footer">'
        'DemoMart AI Support · Powered by LangGraph and Ollama'
        '</div>',
        unsafe_allow_html=True
    )


# =====================================================
# 10. ORDER TRACKING
# =====================================================

elif page == "Order Tracking":

    order_tracking_page()


# =====================================================
# 11. ADMIN DASHBOARD
# =====================================================

elif page == "Admin Dashboard":

    st.markdown(
        '<div class="main-heading">Admin Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="main-subheading">'
        'Monitor customers, orders and support activity.'
        '</div>',
        unsafe_allow_html=True
    )

    customers = get_api_data("/api/customers")
    orders = get_api_data("/api/orders")
    tickets = get_api_data("/api/tickets")

    if not isinstance(customers, list):
        customers = []

    if not isinstance(orders, list):
        orders = []

    if not isinstance(tickets, list):
        tickets = []

    open_tickets = sum(
        1 for ticket in tickets
        if ticket.get("status", "").lower() == "open"
    )

    escalated_tickets = sum(
        1 for ticket in tickets
        if ticket.get("status", "").lower() == "escalated"
    )

    st.markdown("### Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Customers", len(customers))
    col2.metric("Total Orders", len(orders))
    col3.metric("Total Tickets", len(tickets))
    col4.metric("Open Tickets", open_tickets)

    col1, col2 = st.columns(2)

    col1.metric("Escalated Tickets", escalated_tickets)
    col2.metric("Active AI Support", "Online")

    st.divider()

    st.markdown("### 👥 Customer Information")

    if customers:
        st.dataframe(
            pd.DataFrame(customers),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No customer records found.")

    st.markdown("### 📦 Order Management")

    if orders:
        st.dataframe(
            pd.DataFrame(orders),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No order records found.")

    st.markdown("### 🎫 Support Tickets")

    if tickets:
        st.dataframe(
            pd.DataFrame(tickets),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No support tickets found.")

    if st.button("↻ Refresh Dashboard"):
        st.rerun()

    st.markdown(
        '<div class="app-footer">'
        'DemoMart Admin · Customer Support Management'
        '</div>',
        unsafe_allow_html=True
    )
