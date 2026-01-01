# frontend/app.py
import os
import requests
import streamlit as st

# Change this later to your Render backend URL.
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="Travel Quotation AI", page_icon="✈️")
# --- ADD THIS BLOCK ---
st.markdown(
    """
    <style>
    .stApp {
        background-color: #000000;
        color: #FFFFFF;
    }
    /* Optional: darker chat message backgrounds */
    .stChatMessage {
        background-color: #111111 !important;
        color: #FFFFFF !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
st.title("Travel Quotation AI – Form Filling Agent")

st.markdown(
    "This assistant will guide you through creating a travel quotation, step by step."
)

# Initialize chat history in session_state
if "messages" not in st.session_state:
    st.session_state.messages = []  # list of {"role": "user"/"assistant", "content": str}


# Display existing conversation
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# User input box at the bottom
user_input = st.chat_input("Type your message to start or continue a quotation...")

if user_input:
    # 1. Show user message immediately
    with st.chat_message("user"):
        st.markdown(user_input)

    # 2. Add user message to history
    st.session_state.messages.append({"role": "user", "content": user_input})

    # 3. Call backend /chat with full history
    try:
        response = requests.post(
            f"{BACKEND_URL}/chat",
            json={"messages": st.session_state.messages},
            timeout=60,
        )
    except requests.RequestException as e:
        # Network or timeout error
        with st.chat_message("assistant"):
            st.error(f"Error connecting to backend: {e}")
    else:
        if response.status_code != 200:
            # Backend returned HTTP error
            detail = response.text
            with st.chat_message("assistant"):
                st.error(f"Backend error {response.status_code}: {detail}")
        else:
            data = response.json()
            assistant_reply = data.get("reply", "").strip() or "(No response)"

            # 4. Show assistant reply
            with st.chat_message("assistant"):
                st.markdown(assistant_reply)

            # 5. Add assistant reply to history
            st.session_state.messages.append(
                {"role": "assistant", "content": assistant_reply}
            )