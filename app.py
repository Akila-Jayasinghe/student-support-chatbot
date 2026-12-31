"""The chat page of the student support chatbot.
 
Start it from the project folder:  streamlit run app.py
The look of the page is in assets/style.css and .streamlit/config.toml.
"""
 
import streamlit as st
 
from src import config
from src.pipeline import Chatbot
 
TITLE = "Student Support Chatbot"
HINT = "Write your question here"
STYLE = config.ROOT / "assets" / "style.css"
 
NOTICE = """This is a <b>student project, not an official KDU service</b>.
It is a computer program, not a counsellor, and it can make mistakes. Check
important rules with your faculty."""
 
HELP_BAR = """<div class="help-bar" role="region" aria-label="Urgent help">
<strong>Urgent help: talk to a person</strong>
<div>
<a class="call" href="tel:1926">Call 1926</a>
<a class="call" href="tel:1333">Call 1333</a>
<a class="call" href="tel:119">Call 119</a>
</div>
</div>"""
 
CRISIS_CALLS = """<div class="crisis-calls">
<a class="call" href="tel:1926">Call 1926</a>
<a class="call" href="sms:1926">Text 1926</a>
<a class="call" href="tel:1333">Call 1333</a>
<a class="call" href="tel:119">Call 119</a>
</div>"""
 
TOPICS = [   # (icon, support area, example question)
    ("school", "Studies", "What grade do I need to pass a module?"),
    ("edit_calendar", "Exams and time", "My hands shake when the exam starts."),
    ("favorite", "Wellbeing", "I miss home."),
    ("groups", "Support services", "My friend has become very quiet and I am "
                                   "worried. How can I help?"),
    ("payments", "Money", "Am I allowed to have a part-time job?"),
]
 
LABELS = {   # label: (colour, what it means)
    config.LABEL_OFFICIAL: ("green", "Summary of a document published by KDU"),
    config.LABEL_PUBLIC: ("blue", "Advice from another public organisation"),
    config.LABEL_SYNTHETIC: ("orange", "Written for this project, not a real "
                                       "KDU document. Its contacts are "
                                       "invented"),
}
 
TEXT_SIZES = {"Normal": 17, "Large": 20, "Very large": 23}   # pixels
 
 
@st.cache_resource(show_spinner="Starting. This can take a few seconds...")
def load_chatbot():
    """Load everything once, and use it for every message."""
    return Chatbot()
 
 
def new_chat():
    """Forget all messages."""
    st.session_state.messages = []
 
 
# --- Parts of a reply ---------------------------------------------------
 
def show_source(number, passage):
    """Show one source with its label, so the student can judge it."""
    colour, meaning = LABELS[passage["label"]]
    with st.container(border=True):
        st.markdown(f"**[{number}] {passage['title']}**  \n"
                    f":{colour}-badge[{passage['label']}]")
        st.markdown(passage["text"])
        st.markdown(f":small[{meaning}. Section: {passage['heading']}. "
                    f"Published: {passage['published']}.]")
        if passage["url"].startswith("http"):
            for link in passage["url"].split("; "):
                st.link_button("Open the original", link,
                               icon=":material/open_in_new:")
 
 
def show_trace(result):
    """Show every decision in the order in which it was made."""
    rows = "\n".join(f"| {step} | {decision} |"
                     for step, decision in result.trace)
    st.markdown(f"| Step | Decision |\n|---|---|\n{rows}")
 
 
def show_reply(number, message, with_trace):
    """Show the text, the people to contact, the sources and the trace."""
    result = message["result"]
    with st.container(key=f"reply-{number}"):
        st.markdown(result.text)
        if result.kind == "crisis":
            st.html(CRISIS_CALLS)
 
        if result.referrals:
            with st.container(border=True):
                st.markdown(":material/handshake: **People who can help you**")
                for service in result.referrals:
                    st.markdown(f"**{service.title}**  \n{service.contact}")
 
        if result.sources:
            labels = sorted({passage["label"]
                             for _, passage in result.sources})
            st.markdown("Based on: " + " ".join(
                f":{LABELS[label][0]}-badge[{label}]" for label in labels))
            count = len(result.sources)
            with st.expander(f"Check the sources ({count})",
                             icon=":material/menu_book:"):
                for place, passage in result.sources:
                    show_source(place, passage)
 
        if with_trace:
            with st.expander("How this reply was made", expanded=True,
                             icon=":material/account_tree:"):
                show_trace(result)
        switch = "on" if message["ontology"] else "off"
        st.markdown(f":small[{result.seconds:.1f} s · ontology {switch}]")
 
 
# --- Parts of the page --------------------------------------------------
 
def sidebar():
    """Draw the settings, and return the two project switches."""
    with st.sidebar:
        st.subheader("Settings", anchor=False)
        size = st.segmented_control("Text size", list(TEXT_SIZES),
                                    default="Normal", required=True,
                                    width="stretch")
        st.html(f"<style>html {{ font-size: {TEXT_SIZES[size]}px }}</style>")
        st.markdown(":small[The page uses the light or dark mode of your "
                    "device.]")
 
        st.subheader("Your privacy", anchor=False)
        st.markdown("Your messages stay on this computer. They are not saved, "
                    "and they disappear when you close the page.")
 
        st.subheader("What the labels mean", anchor=False)
        for label, (colour, meaning) in LABELS.items():
            st.markdown(f":{colour}-badge[{label}]  \n{meaning}.")
 
        st.subheader("For the project", anchor=False)
        ontology = st.toggle("Use the ontology", value=True,
                             help="Turn it off to compare the search. "
                                  "The crisis check always stays on.")
        trace = st.toggle("Show how each reply was made")
    return ontology, trace
 
 
def topic_cards():
    """Offer one question for each area, and return the one clicked."""
    clicked = None
    st.subheader("How can I help you today?", anchor=False)
    st.markdown("Write in your own words below, or choose an example.")
    for place, (icon, area, question) in enumerate(TOPICS):
        if place % 2 == 0:   # two cards in a row, or one on a phone
            columns = st.columns(2)
        card = columns[place % 2]
        if card.button(f"**{area}**  \n{question}", key=f"topic-{place}",
                       icon=f":material/{icon}:", width="stretch", wrap=True):
            clicked = question
    return clicked
 
 
def first_question():
    """Show the topics and the first question box, until there is a chat."""
    home = st.empty()
    with home.container():
        clicked = topic_cards()
        with st.container(key="first"):
            written = st.chat_input(HINT, max_chars=500, key="first-question")
    if clicked or written:
        home.empty()
    return written or clicked
 
 
def show_question(number, text):
    """Show the student's message in a bubble on the right."""
    with st.container(key=f"user-{number}"):
        st.text(text)
 
 
# --- The page -----------------------------------------------------------
 
st.set_page_config(page_title=TITLE, page_icon=":material/forum:")
st.html(STYLE)
with st.container(key="help"):
    st.html(HELP_BAR)
st.html(f'<div class="brand"><h1>{TITLE}</h1>'
        "<p>Answers from university documents, with their sources.</p></div>")
st.html(f'<div class="notice">{NOTICE}</div>')
 
use_ontology, with_trace = sidebar()
messages = st.session_state.setdefault("messages", [])
chatbot = load_chatbot()
 
for number, message in enumerate(messages):
    if message["role"] == "user":
        show_question(number, message["text"])
    else:
        show_reply(number, message, with_trace)
 
if messages:
    st.button("Start a new chat", icon=":material/refresh:", on_click=new_chat)
    question = st.chat_input(HINT, max_chars=500)
else:
    question = first_question()
 
if question:
    earlier = [message["text"] for message in messages
               if message["role"] == "user"]
    show_question(len(messages), question)
    with st.spinner("Looking in the documents. Please wait a moment..."):
        result = chatbot.ask(question, earlier[-1] if earlier else None,
                             use_ontology)
    messages.append({"role": "user", "text": question})
    messages.append({"role": "assistant", "result": result,
                     "ontology": use_ontology})
    st.rerun()
 