
import streamlit as st

from style import apply_theme
from ovacare_agent import (
    get_ovacare_response,
    create_thread_id,
    get_conversation_history
)
from database import get_threads
from langchain_core.messages import HumanMessage, AIMessage

st.set_page_config(
    page_title="OvaCare Assistant",
    page_icon="🤖",
    layout="wide"
)

apply_theme()

st.title("🤖 OvaCare Assistant")
st.write("Your personal women's health companion.")
st.divider()


def welcome_message():
    return AIMessage(
        content="Hello! 🌸 Welcome to OvaCare. How are you feeling today?"
    )


if "thread_id" not in st.session_state:
    st.session_state.thread_id = create_thread_id()

if "messages" not in st.session_state:
    saved_history = get_conversation_history(
        st.session_state.thread_id
    )
    st.session_state.messages = (
        saved_history if saved_history else [welcome_message()]
    )


threads = get_threads()
thread_titles = {
    row["thread_id"]: row["title"] for row in threads
}
thread_ids = list(thread_titles.keys())

if st.session_state.thread_id not in thread_ids:
    thread_ids.insert(0, st.session_state.thread_id)
    thread_titles[st.session_state.thread_id] = "Current Conversation"


col1, col2 = st.columns([4, 1])

with col1:
    st.subheader("How can I help you today?")

with col2:
    if st.button("＋ New Chat", use_container_width=True):
        st.session_state.thread_id = create_thread_id()
        st.session_state.messages = [welcome_message()]
        st.rerun()


selected_thread = st.selectbox(
    "Your saved conversations",
    options=thread_ids,
    index=thread_ids.index(st.session_state.thread_id),
    format_func=lambda thread_id: thread_titles.get(
        thread_id, "Conversation"
    ),
    key=f"conversation_selector_{st.session_state.thread_id}"
)

if selected_thread != st.session_state.thread_id:
    st.session_state.thread_id = selected_thread

    saved_history = get_conversation_history(selected_thread)

    st.session_state.messages = (
        saved_history if saved_history else [welcome_message()]
    )

    st.rerun()


st.caption(
    "Your conversations are saved locally in OvaCare's SQLite databases."
)
st.divider()


for message in st.session_state.messages:
    role = "user" if isinstance(message, HumanMessage) else "assistant"

    with st.chat_message(role):
        st.markdown(message.content)


user_message = st.chat_input(
    "Ask OvaCare something...",
    key=f"chat_input_{st.session_state.thread_id}"
)

if user_message and user_message.strip():

    human_message = HumanMessage(content=user_message.strip())

    st.session_state.messages.append(human_message)

    with st.chat_message("user"):
        st.markdown(human_message.content)

    try:
        with st.chat_message("assistant"):
            with st.spinner("OvaCare is thinking... 🌸"):

                response = get_ovacare_response(
                    human_message,
                    st.session_state.thread_id
                )

                st.markdown(response)

        st.session_state.messages.append(
            AIMessage(content=response)
        )

    except Exception as error:
        st.error(
            "Sorry! Something went wrong while connecting to OvaCare AI."
        )
        st.caption(str(error))


st.divider()

st.caption(
    "OvaCare provides general wellness information and does not diagnose "
    "medical conditions or replace professional medical advice."
)
