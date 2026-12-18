import os
import streamlit as st
from dotenv import load_dotenv

from src.rag import build_or_load_index


load_dotenv()

st.set_page_config(
    page_title="Personal Bio Chatbot",
    page_icon=":briefcase:",
    layout="wide",
)


def initialize_chatbot(force_rebuild: bool = False):
    return build_or_load_index(force_rebuild=force_rebuild)


st.title("Personal Bio Chatbot")
st.caption("Ask questions about my experience, skills, projects, and career goals.")

if not os.getenv("OPENAI_API_KEY"):
    st.error(
        "OPENAI_API_KEY is not set. Add it to a `.env` file before starting the app."
    )
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Profile")
    st.write("Chat with the information in `data/`.")

    if st.button("Rebuild index", use_container_width=True):
        st.session_state.pop("chat_engine", None)
        st.session_state.pop("index_status", None)
        st.session_state.force_rebuild = True
        st.rerun()

    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

if "chat_engine" not in st.session_state:
    with st.spinner("Loading the persistent profile index..."):
        try:
            index, status = initialize_chatbot(
                force_rebuild=st.session_state.pop("force_rebuild", False)
            )
            st.session_state.chat_engine = index.as_chat_engine(
                chat_mode="condense_plus_context",
                similarity_top_k=4,
            )
            st.session_state.index_status = status
        except Exception as exc:
            st.error(f"Could not initialize the chatbot: {exc}")
            st.stop()

st.success(st.session_state.index_status)

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask me about your profile")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = st.session_state.chat_engine.chat(prompt)
        st.markdown(str(response))

    st.session_state.messages.append(
        {"role": "assistant", "content": str(response)}
    )
