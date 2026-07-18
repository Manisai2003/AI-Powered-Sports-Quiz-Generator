import streamlit as st
from src.generator import compile_quiz_data
from src.database import setup_and_populate_db


# 1. Warm up and initialize the vector DB with offline facts on startup
@st.cache_resource
def prepare_knowledge_base():
    setup_and_populate_db()


prepare_knowledge_base()

# 2. Page configuration
st.set_page_config(page_title="Sports Quiz Agent", page_icon="🏆", layout="centered")

st.title("🏆 AI-Powered Sports Quiz Generator")
st.write(
    "Grounded in real facts using RAG (ChromaDB historical data + live DuckDuckGo web search)."
)

# 3. Sidebar inputs
st.sidebar.header("Quiz Settings")
sport_choice = st.sidebar.selectbox("Select Sport", ["Cricket", "Football", "Badminton"])
difficulty = st.sidebar.select_slider("Select Difficulty", options=["Easy", "Medium", "Hard"])
num_questions = st.sidebar.slider("Number of Questions", min_value=2, max_value=6, value=4)

# 4. Session state so the quiz + user answers persist across reruns
if "quiz_questions" not in st.session_state:
    st.session_state.quiz_questions = None
    st.session_state.quiz_context = None
    st.session_state.user_answers = {}

# 5. Generate button
if st.sidebar.button("Generate Fresh Quiz", use_container_width=True):
    with st.spinner("Fetching historical facts & scouring the live web..."):
        try:
            questions, context_used = compile_quiz_data(sport_choice, difficulty, num_questions)
            if not questions:
                st.error("The model didn't return a parseable quiz. Try again.")
            else:
                st.session_state.quiz_questions = questions
                st.session_state.quiz_context = context_used
                st.session_state.user_answers = {}
                st.success("Quiz created successfully!")
        except Exception as e:
            st.error(f"Failed to generate quiz: {e}")

# 6. Render the quiz
if st.session_state.quiz_questions:
    st.subheader(f"Current Quiz: {sport_choice} ({difficulty})")

    for i, q in enumerate(st.session_state.quiz_questions):
        st.markdown(f"**Q{i + 1}. {q['question']}**")

        option_labels = [f"{letter}) {text}" for letter, text in q["options"].items()]
        choice = st.radio(
            f"Select an answer for Q{i + 1}",
            option_labels,
            key=f"q_{i}",
            label_visibility="collapsed"
        )
        selected_letter = choice.split(")")[0] if choice else None

        if st.button(f"Check Answer #{i + 1}", key=f"check_{i}"):
            st.session_state.user_answers[i] = selected_letter

        if i in st.session_state.user_answers:
            picked = st.session_state.user_answers[i]
            correct = q["correct_answer"]
            if picked == correct:
                st.success(f"✅ Correct! {q['explanation']}")
            else:
                st.error(f"❌ Not quite. Correct answer: {correct}) {q['options'][correct]}\n\n{q['explanation']}")

        st.divider()

    with st.expander("🔍 Inspect Ground Truth (RAG Context Used)"):
        st.code(st.session_state.quiz_context, language="markdown")
else:
    st.info("Choose your settings in the sidebar and click **Generate Fresh Quiz** to begin.")
