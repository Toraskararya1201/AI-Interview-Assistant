
import streamlit as st
from pymongo.errors import PyMongoError

from report_generator import generate_evaluation_pdf
from resume_parser import extract_resume_text
from skill_extractor import extract_skills

from database import (
    save_evaluation,
    save_session,
    get_dashboard_stats,
    get_session_performance,
    get_sessions
)

from llm import (
    MAX_ANSWER_CHARS,
    evaluate_answer,
    generate_response
)


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="AI Interview Assistant",
    page_icon="🤖",
    layout="wide"
)


# ==================================================
# SESSION STATE INITIALIZATION
# ==================================================

defaults = {
    "questions": None,
    "evaluations": {},
    "batch": 0,
    "session_id": None,
    "resume_text": "",
    "selected_skills": [],
    "current_topic": "",
    "current_difficulty": "Beginner"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("🤖 Interview Assistant")
st.sidebar.caption("Your personal interview preparation tool")

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Practice",
        "Session History"
    ],
    key="navigation"
)

st.sidebar.divider()

st.sidebar.caption("AI-powered interview preparation")


# ==================================================
# PAGE 1: DASHBOARD
# ==================================================

if page == "Dashboard":

    st.title("📊 LLM Evaluation Dashboard")

    st.write(
        "Track your interview preparation and "
        "monitor your performance."
    )

    try:
        stats = get_dashboard_stats()
        performance = get_session_performance()

        # METRIC CARDS

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Sessions",
            stats["total_sessions"]
        )

        col2.metric(
            "Total Questions",
            stats["total_questions"]
        )

        col3.metric(
            "Answers Evaluated",
            stats["total_evaluated"]
        )

        col4.metric(
            "Average Score",
            f"{stats['average_score']}/10"
        )

        st.divider()

        # TOPIC DISTRIBUTION

        st.subheader("📚 Practice by Topic")

        if stats["topic_counts"]:

            topic_data = {
                "Topic": list(stats["topic_counts"].keys()),
                "Sessions": list(stats["topic_counts"].values())
            }

            st.bar_chart(
                topic_data,
                x="Topic",
                y="Sessions",
                horizontal=True
            )

        else:
            st.info("No practice sessions available yet.")

        st.divider()

        # SESSION PERFORMANCE

        st.subheader("📈 Session Performance")

        if performance:

            performance_data = {
                "Session": [
                    f"Session {i + 1} - {item['topic']}"
                    for i, item in enumerate(performance)
                ],
                "Average Score": [
                    item["average_score"]
                    for item in performance
                ]
            }

            st.bar_chart(
                performance_data,
                x="Session",
                y="Average Score",
                horizontal=True
            )

        else:
            st.info(
                "Evaluate some answers to see your performance."
            )

    except Exception as error:
        st.error(f"Unable to load dashboard: {error}")


# ==================================================
# PAGE 2: PRACTICE
# ==================================================

elif page == "Practice":

    st.title("🤖 AI Interview Assistant")

    st.write(
        "Prepare for technical interviews with questions, "
        "answers, examples, and follow-up questions."
    )

    st.divider()

    # ----------------------------------------------
    # RESUME UPLOAD
    # ----------------------------------------------

    st.subheader("📄 Practice Using Your Resume")

    uploaded_resume = st.file_uploader(
        "Upload your resume (PDF)",
        type=["pdf"],
        key="resume_uploader"
    )

    if uploaded_resume is not None:

        try:
            resume_text = extract_resume_text(uploaded_resume)

            st.session_state.resume_text = resume_text

            st.success(
                "Resume uploaded and text extracted!"
            )

            with st.expander("Preview extracted resume text"):
                st.text(resume_text)

            skills = extract_skills(resume_text)

            st.subheader("🛠️ Skills Found in Your Resume")

            if skills:

                selected_skills = st.multiselect(
                    "Select skills you want to practise",
                    options=skills,
                    default=skills,
                    key="resume_skills"
                )

                st.session_state.selected_skills = selected_skills

            else:
                st.warning("No matching skills found.")

                st.session_state.selected_skills = []

        except ValueError as error:
            st.error(str(error))

    st.divider()

    # ----------------------------------------------
    # PRACTICE CONFIGURATION
    # ----------------------------------------------

    st.subheader("Configure Your Practice")

    practice_mode = st.radio(
        "Choose your practice mode",
        [
            "Topic-Based Practice",
            "Resume-Based Practice"
        ],
        horizontal=True
    )

    topic = ""

    with st.form("interview_form"):

        if practice_mode == "Topic-Based Practice":

            topic = st.text_input(
                "Technical Topic",
                placeholder="Example: Python, SQL, Data Structures",
                max_chars=80
            )

        else:

            selected_skills = st.session_state.get(
                "selected_skills", []
            )

            if selected_skills:

                st.write("Selected resume skills:")
                st.write(", ".join(selected_skills))

            else:
                st.warning(
                    "Upload your resume and select skills first."
                )

        difficulty = st.selectbox(
            "Difficulty Level",
            ["Beginner", "Intermediate", "Advanced"]
        )

        num_questions = st.slider(
            "Number of Questions",
            min_value=1,
            max_value=10,
            value=5
        )

        submitted = st.form_submit_button(
            "Generate Questions",
            type="primary"
        )

    # ----------------------------------------------
    # QUESTION GENERATION
    # ----------------------------------------------

    if submitted:

        generation_topic = None

        if practice_mode == "Topic-Based Practice":

            if not topic.strip():
                st.warning("Please enter a technical topic.")

            else:
                generation_topic = topic.strip()

        else:

            selected_skills = st.session_state.get(
                "selected_skills", []
            )

            if not selected_skills:
                st.warning(
                    "Please upload a resume and select at least one skill."
                )

            else:
                generation_topic = ", ".join(selected_skills)

        if generation_topic:

            try:

                with st.spinner("Preparing your questions..."):

                    questions = generate_response(
                        generation_topic,
                        difficulty,
                        num_questions
                    )

            except (ValueError, RuntimeError) as error:

                st.session_state.questions = None

                st.error(str(error))

            else:

                st.session_state.questions = questions
                st.session_state.evaluations = {}

                st.session_state.batch += 1
                st.session_state.session_id = None

                # SAVE CURRENT SESSION DETAILS
                st.session_state.current_topic = generation_topic
                st.session_state.current_difficulty = difficulty

                try:

                    session_id = save_session(
                        generation_topic,
                        difficulty,
                        questions
                    )

                    st.session_state.session_id = session_id

                    st.success(
                        "Questions generated and saved successfully!"
                    )

                    st.caption(f"Session ID: {session_id}")

                except PyMongoError as error:

                    st.error(
                        f"Questions generated, but not saved: {error}"
                    )

    # ----------------------------------------------
    # DISPLAY QUESTIONS AND EVALUATIONS
    # ----------------------------------------------

    if st.session_state.questions:

        st.divider()

        st.subheader("Your Interview Questions")

        evaluations = st.session_state.evaluations

        batch = st.session_state.batch

        for i, item in enumerate(
            st.session_state.questions,
            start=1
        ):

            with st.container(border=True):

                st.markdown(f"**Question {i}**")

                st.write(item["question"])

                answer = st.text_area(
                    "Your answer",
                    key=f"answer_{batch}_{i}",
                    max_chars=MAX_ANSWER_CHARS
                )

                if st.button(
                    "Evaluate my answer",
                    key=f"evaluate_{batch}_{i}"
                ):

                    evaluations.pop(i, None)

                    try:

                        with st.spinner("Checking your answer..."):

                            result = evaluate_answer(
                                item["question"],
                                item["answer"],
                                answer
                            )

                        evaluations[i] = result

                        if st.session_state.session_id:

                            save_evaluation(
                                st.session_state.session_id,
                                i - 1,
                                answer,
                                result
                            )

                            st.success("Answer and score saved.")

                    except (ValueError, RuntimeError) as error:
                        st.error(str(error))

                    except PyMongoError as error:
                        st.error(f"Score not saved: {error}")

                if i in evaluations:

                    result = evaluations[i]

                    st.metric(
                        "Score",
                        f"{result['score']}/10"
                    )

                    st.markdown("**What was good**")
                    st.write(result["strengths"])

                    st.markdown("**What to improve**")
                    st.write(result["improvements"])

                    st.markdown("**A better answer**")
                    st.write(result["better_answer"])

                with st.expander(
                    "Show expected answer, example and follow-up"
                ):

                    st.markdown("**Expected Answer**")
                    st.write(item["answer"])

                    st.markdown("**Practical Example**")
                    st.write(item["example"])

                    st.markdown("**Follow-up Question**")
                    st.write(item["follow_up"])

        # ----------------------------------------------
        # DOWNLOAD EVALUATION SUMMARY
        # ----------------------------------------------

        if st.session_state.evaluations:

            st.divider()
            st.subheader("📥 Download Your Evaluation")

            try:
                pdf_file = generate_evaluation_pdf(
                    topic=st.session_state.current_topic,
                    difficulty=st.session_state.current_difficulty,
                    questions=st.session_state.questions,
                    evaluations=st.session_state.evaluations
                )

                st.download_button(
                    label="📥 Download Evaluation Summary",
                    data=pdf_file,
                    file_name="interview_evaluation_summary.pdf",
                    mime="application/pdf",
                    key=f"download_evaluation_{st.session_state.batch}"
                )

                st.success("Your evaluation report is ready!")

            except Exception as error:
                st.error(f"PDF generation failed: {error}")


# ==================================================
# PAGE 3: SESSION HISTORY
# ==================================================

elif page == "Session History":

    st.title("📚 Session History")

    st.write(
        "Review your previous interview practice sessions "
        "and evaluation results."
    )

    st.divider()

    try:

        sessions = get_sessions()

        if not sessions:

            st.info("No previous sessions found.")

        else:

            st.write(
                f"**Total saved sessions: {len(sessions)}**"
            )

            for index, session in enumerate(sessions, start=1):

                questions = session.get("questions", [])

                scores = [
                    question["evaluation"]["score"]
                    for question in questions
                    if question.get("evaluation")
                ]

                average_score = (
                    round(sum(scores) / len(scores), 2)
                    if scores else None
                )

                created_at = session.get("created_at")

                date_text = (
                    created_at.strftime("%d %b %Y, %I:%M %p")
                    if created_at else "Date unavailable"
                )

                topic = session.get("topic", "Unknown")

                difficulty = session.get(
                    "difficulty", "Unknown"
                )

                with st.expander(
                    f"Session {index} | {topic} | {date_text}"
                ):

                    col1, col2, col3 = st.columns(3)

                    col1.metric("Difficulty", difficulty)

                    col2.metric(
                        "Questions",
                        len(questions)
                    )

                    col3.metric(
                        "Average Score",
                        f"{average_score}/10"
                        if average_score is not None
                        else "Not evaluated"
                    )

                    st.divider()

                    for q_index, question in enumerate(
                        questions,
                        start=1
                    ):

                        st.markdown(
                            f"**Question {q_index}**"
                        )

                        st.write(question.get("question", ""))

                        if question.get("user_answer"):

                            st.markdown("**Your Answer**")

                            st.write(question["user_answer"])

                        evaluation = question.get("evaluation")

                        if evaluation:

                            st.metric(
                                "Evaluation Score",
                                f"{evaluation.get('score', 0)}/10"
                            )

                            st.markdown("**Strengths**")
                            st.write(evaluation.get("strengths", ""))

                            st.markdown("**Improvements**")
                            st.write(evaluation.get("improvements", ""))

                            st.markdown("**Better Answer**")
                            st.write(
                                evaluation.get("better_answer", "")
                            )

                        else:
                            st.info(
                                "This question has not been evaluated."
                            )

                        st.divider()

    except PyMongoError as error:

        st.error(f"Unable to retrieve session history: {error}")
