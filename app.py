"""The chat page of the student support chatbot.

Start it from the project folder:  streamlit run app.py
"""

import streamlit as st

from src import config
from src.pipeline import Chatbot

LABELS = {   # label: (colour, what it means)
    config.LABEL_OFFICIAL: ("green", "Summary of a document published by KDU"),
    config.LABEL_PUBLIC: ("blue", "Advice from another public organisation"),
    config.LABEL_SYNTHETIC: ("orange", ("Written for this project, not a real "
                                       "KDU document. Its contacts are "
                                       "invented")),
}

EXAMPLES = {   # support area: example question
    "Studies": "What grade do I need to pass a module?",
    "Exams and time": "My hands shake when the exam starts.",
    "Wellbeing": "I miss home.",
    "Support services": "My friend has become very quiet and I am worried. "
                        "How can I help?",
    "Money": "Am I allowed to have a part-time job?",
}

NOTICE = """This is a student project, **not an official KDU service**. It is a
computer program, not a counsellor, and it can make mistakes. Check important
rules with your faculty."""


@st.cache_resource(show_spinner="Loading the documents and the ontology...")
def load_chatbot():
    """Load everything once, and use it for every message."""
    return Chatbot()


def show_source(number, passage):
    """Show one source with its label, so the student can judge it."""
    colour, meaning = LABELS[passage["label"]]
    with st.container(border=True):
        st.markdown(f"**[{number}] {passage['title']}** "
                    f":{colour}-badge[{passage['label']}]")
        st.caption(f"{meaning}. Section: {passage['heading']}. "
                   f"Published: {passage['published']}.")
        st.markdown(passage["text"])
        if passage["url"].startswith("http"):
            links = passage["url"].split("; ")
            st.markdown(" · ".join(f"[Open the original]({link})"
                                   for link in links))


def show_reply(message):
    """Show the text, the people to contact and the sources."""
    result = message["result"]
    if result.kind in ("crisis", "error"):
        with st.container(border=True):
            st.markdown(result.text)
    else:
        st.markdown(result.text)

    if result.referrals:
        with st.container(border=True):
            st.markdown("**People who can help you**")
            for service in result.referrals:
                st.markdown(f"- **{service.title}**: {service.contact}")

    if result.sources:
        labels = sorted({passage["label"] for _, passage in result.sources})
        st.markdown("Sources: " + " ".join(
            f":{LABELS[label][0]}-badge[{label}]" for label in labels))
        with st.expander(f"Read the sources ({len(result.sources)})"):
            for number, passage in result.sources:
                show_source(number, passage)

    st.caption(f"{result.seconds:.1f} s")


def sidebar():
    """Draw the sidebar."""
    with st.sidebar:
        st.subheader("Need help now?")
        st.markdown("**1926**: National Mental Health Helpline, call or text  \n"
                    "**1333**: CCCline, call  \n"
                    "**119**: police emergency")
        st.caption("1926 and 1333 are free, confidential and open 24 hours.")

        st.subheader("What the labels mean")
        for label, (colour, meaning) in LABELS.items():
            st.markdown(f":{colour}-badge[{label}]  \n{meaning}.")

        st.subheader("Your privacy")
        st.caption("Your messages stay on this computer. They are not saved, "
                   "and they disappear when you close the page.")
        if st.button("Clear the chat", width="stretch"):
            st.session_state.messages = []


def example_buttons():
    """Offer one question for each area, and return the one clicked."""
    clicked = None
    st.markdown("Ask a question in your own words, or try an example:")
    for area, question in EXAMPLES.items():
        if st.button(f"**{area}**: {question}", width="stretch"):
            clicked = question
    return clicked


st.set_page_config(page_title="Student Support Chatbot", page_icon="💬")
st.title("Student Support Chatbot")
st.info(NOTICE)

sidebar()
messages = st.session_state.setdefault("messages", [])
chatbot = load_chatbot()

question = st.chat_input("Write your question here", max_chars=500)
if not messages and not question:
    question = example_buttons()

for message in messages:
    with st.chat_message(message["role"]):
        if message["role"] == "user":
            st.text(message["text"])
        else:
            show_reply(message)

if question:
    earlier = [message["text"] for message in messages
               if message["role"] == "user"]
    with st.chat_message("user"):
        st.text(question)
    with st.chat_message("assistant"):
        with st.spinner("Looking in the documents..."):
            result = chatbot.ask(question, earlier[-1] if earlier else None)
    messages.append({"role": "user", "text": question})
    messages.append({"role": "assistant", "result": result})
    st.rerun()