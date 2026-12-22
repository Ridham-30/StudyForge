import streamlit as st
import pandas as pd
import re
import random
from collections import Counter

st.set_page_config(
    page_title="StudyForge AI",
    page_icon="🎓",
    layout="wide"
)

st.markdown("""
<style>
.main {background-color: #f7f8fc;}
h1 {color: #4936a8;}
.stButton>button {
    border-radius: 10px;
    background: #5946bd;
    color: white;
    border: none;
}
</style>
""", unsafe_allow_html=True)

st.title("🎓 StudyForge AI")
st.caption("Your Personal AI-Powered Study & Revision Assistant")
st.info("Offline Demo Mode: Uses local educational text processing. No paid API required.")

def sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if len(s.strip()) > 15]

def summarize(text, count=4):
    parts = sentences(text)
    if not parts:
        return "Please enter more detailed notes."
    words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
    common = Counter(words)
    scored = []
    for i, sentence in enumerate(parts):
        score = sum(common[w.lower()] for w in re.findall(r'\b[a-zA-Z]{4,}\b', sentence))
        scored.append((score, i, sentence))
    selected = sorted(sorted(scored, reverse=True)[:count], key=lambda x: x[1])
    return " ".join(x[2] for x in selected)

def explain(question, notes):
    if notes.strip():
        parts = sentences(notes)
        terms = set(re.findall(r'\w+', question.lower()))
        matches = []
        for sentence in parts:
            overlap = len(terms & set(re.findall(r'\w+', sentence.lower())))
            if overlap:
                matches.append((overlap, sentence))
        matches.sort(reverse=True)
        if matches:
            return "Based on your supplied notes:\n\n" + "\n".join(
                "• " + item[1] for item in matches[:3]
            )
        return ("Your notes do not contain enough matching information "
                "to answer this question reliably. Please add relevant notes.")
    return ("General offline response: Please add your class notes or syllabus "
            "to receive a context-based explanation. This demo does not connect "
            "to a live generative AI model.")

def make_flashcards(text):
    return [
        {"Question": f"What is the main idea of sentence {i+1}?",
         "Answer": s}
        for i, s in enumerate(sentences(text)[:10])
    ]

def make_quiz(text):
    parts = sentences(text)
    if len(parts) < 2:
        return []
    questions = []
    for i, correct in enumerate(parts[:5]):
        others = [x for j, x in enumerate(parts) if j != i]
        options = [correct] + others[:3]
        random.Random(i).shuffle(options)
        questions.append({
            "question": f"Which statement is supported by the notes? (Question {i+1})",
            "options": options,
            "answer": correct
        })
    return questions

if "score" not in st.session_state:
    st.session_state.score = 0

with st.sidebar:
    st.title("📚 Study Menu")
    page = st.radio(
        "Choose a module",
        ["Dashboard", "AI Q&A", "Concept Explainer",
         "Quiz Generator", "Flashcards",
         "Notes Summarizer", "Study Planner"]
    )
    st.divider()
    st.caption("StudyForge AI | BCA Project")

st.sidebar.success("Offline mode active")

if page == "Dashboard":
    st.header("Welcome to your study space!")
    st.write("Learn, revise and prepare smarter with StudyForge AI.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Study Modules", "6")
    c2.metric("Mode", "Offline")
    c3.metric("API Cost", "₹0")
    st.subheader("What can you do?")
    st.markdown("""
    - 💬 Ask questions using your notes.
    - 🧠 Understand difficult concepts.
    - 📝 Generate revision quizzes.
    - 🃏 Create active-recall flashcards.
    - 📖 Summarize long notes.
    - 📅 Build a daily study timetable.
    """)
    st.success("Select a module from the sidebar to begin.")

elif page == "AI Q&A":
    st.header("💬 Study Question & Answer")
    notes = st.text_area("Paste your study notes (optional)", height=180)
    question = st.text_input("Ask your question")
    if st.button("Find Answer"):
        if question.strip():
            st.write(explain(question, notes))
        else:
            st.warning("Please enter a question.")

elif page == "Concept Explainer":
    st.header("🧠 Concept Explainer")
    topic = st.text_input("Enter a concept or topic")
    notes = st.text_area("Add your class notes for a grounded explanation")
    if st.button("Explain Concept"):
        if topic.strip():
            if notes.strip():
                st.write(explain(topic, notes))
            else:
                st.info("No source notes provided. This is a general offline explanation request.")
                st.write(
                    f"To understand {topic}, start by defining the term, "
                    "identify its key features, study a practical example, "
                    "and revise the concept in your own words. "
                    "Add your syllabus notes for a more specific explanation."
                )
        else:
            st.warning("Enter a topic first.")

elif page == "Quiz Generator":
    st.header("📝 Topic-Based Quiz")
    st.write("Paste notes containing at least two sentences.")
    notes = st.text_area("Your notes", height=200)
    if st.button("Generate Quiz"):
        quiz = make_quiz(notes)
        if quiz:
            st.session_state.quiz = quiz
        else:
            st.warning("Please provide at least two detailed sentences.")
    if "quiz" in st.session_state:
        score = 0
        for i, item in enumerate(st.session_state.quiz):
            st.markdown(f"**Q{i+1}. {item['question']}**")
            answer = st.radio(
                "Choose the correct statement",
                item["options"],
                key=f"quiz_{i}"
            )
            if answer == item["answer"]:
                score += 1
        if st.button("Check My Score"):
            st.success(f"Your score: {score}/{len(st.session_state.quiz)}")

elif page == "Flashcards":
    st.header("🃏 Revision Flashcards")
    notes = st.text_area("Paste your notes", height=180)
    if st.button("Create Flashcards"):
        cards = make_flashcards(notes)
        if cards:
            st.session_state.cards = cards
        else:
            st.warning("Please enter some detailed notes.")
    if "cards" in st.session_state:
        for i, card in enumerate(st.session_state.cards):
            with st.expander(card["Question"]):
                st.write(card["Answer"])

elif page == "Notes Summarizer":
    st.header("📖 Notes Summarizer")
    notes = st.text_area("Paste your chapter or study notes", height=250)
    amount = st.slider("Number of key sentences", 1, 10, 4)
    if st.button("Summarize Notes"):
        if notes.strip():
            st.subheader("Your Summary")
            st.write(summarize(notes, amount))
        else:
            st.warning("Please paste your notes.")

elif page == "Study Planner":
    st.header("📅 Personal Study Planner")
    subject = st.text_input("Subject name")
    hours = st.number_input("Available study hours", 1, 12, 3)
    topics = st.text_area("Topics to cover (one per line)")
    if st.button("Create My Study Plan"):
        items = [x.strip() for x in topics.splitlines() if x.strip()]
        if items:
            per_topic = hours * 60 // len(items)
            plan = pd.DataFrame({
                "Study Topic": items,
                "Suggested Minutes": [per_topic] * len(items)
            })
            st.subheader(f"Study Plan: {subject}")
            st.dataframe(plan, use_container_width=True)
            st.success("Remember to take short breaks between sessions.")
        else:
            st.warning("Enter at least one topic.")

st.divider()
st.caption("StudyForge AI | Educational BCA Project | Offline Demonstration")
