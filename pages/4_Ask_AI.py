import os
import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

# This sets up the page and checks if the user is logged in.
st.set_page_config(page_title="Ask AI", layout="wide")
require_login()


# This finds the API key.
def find_api_key():
    key = os.environ.get("AI_API_KEY")

    if key:
        return key

    try:
        return st.secrets["AI_API_KEY"]
    except Exception:
        return None


st.title("Ask AI about your data")
st.caption(f"Provider: {AI_PROVIDER}")

# This checks if the API key is available.
api_key = find_api_key()

if not api_key:
    st.info(
        "This page needs an API key. "
        "Get a key from console.groq.com and add it "
        "to .streamlit/secrets.toml."
    )
    st.stop()

# This loads the data from the database.
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run python load_data.py first.")
    st.stop()

# This stores the chat history.
if "chat" not in st.session_state:
    st.session_state["chat"] = []

# This displays previous messages.
for message in st.session_state["chat"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# This allows the user to ask questions.
question = st.chat_input("Ask a question about the data")

if question:
    with st.chat_message("user"):
        st.write(question)

    with st.spinner("Thinking..."):
        answer = ask_ai(
            question, df, api_key, st.session_state["chat"]
        )

    with st.chat_message("assistant"):
        st.write(answer)

    # This saves the question and answer.
    st.session_state["chat"] += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer}
    ]

# This clears the chat history.
if st.session_state["chat"] and st.button("Clear chat"):
    st.session_state["chat"] = []
    st.rerun()