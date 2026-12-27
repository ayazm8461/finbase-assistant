"""Step 4: chat screen with follow-up questions."""
import os

import streamlit as st
from google import genai

from answer import MODEL, answer

REWRITE = """Rewrite the last question so it can be understood on its own,
using the earlier questions only to fill in what is missing.
If it is already complete or starts a new topic, return it unchanged.
Return only the question.

Earlier questions:
{history}

Last question: {question}
"""


def standalone(question, history):
    if not history:
        return question
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    reply = client.models.generate_content(
        model=MODEL,
        contents=REWRITE.format(history="\n".join(history[-4:]), question=question))
    return (reply.text or question).strip()


def show(message):
    with st.chat_message(message["role"]):
        st.markdown(message["text"])
        if message.get("sources"):
            with st.expander("Sources"):
                for s in message["sources"]:
                    st.markdown(f"**[{s['number']}] {s['source']}**, page {s['page']}  \n"
                                f"{s['section']}")


st.set_page_config(page_title="FinBase Support", page_icon="💬")
st.title("FinBase Support")
st.caption("Ask about deposits, UPI, credit cards, savings, loans or KYC.")

if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.history = []

if st.sidebar.button("New chat"):
    st.session_state.messages = []
    st.session_state.history = []

for message in st.session_state.messages:
    show(message)

question = st.chat_input("Type your question")
if question and question.strip():
    user = {"role": "user", "text": question}
    st.session_state.messages.append(user)
    show(user)
    try:
        with st.spinner("Searching the documents..."):
            full_question = standalone(question, st.session_state.history)
            text, sources = answer(full_question)
        st.session_state.history.append(full_question)
    except Exception as error:
        print("Error:", error)
        text, sources = "Sorry, something went wrong. Please try again in a minute.", []
    reply = {"role": "assistant", "text": text, "sources": sources}
    st.session_state.messages.append(reply)
    show(reply)
