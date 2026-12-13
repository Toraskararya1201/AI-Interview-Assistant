import streamlit as st
from pymongo.errors import PyMongoError

from database import save_evaluation, save_session
from llm import MAX_ANSWER_CHARS, evaluate_answer, generate_response

st.set_page_config(
    page_title="AI Interview Assistant",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 AI Interview Assistant")
st.write(
    "Prepare for technical interviews with questions, "
    "answers, examples, and follow-up questions."
)

st.divider()
st.subheader("Configure Your Practice")

with st.form("interview_form"):
    topic = st.text_input(
        "Technical Topic",
        placeholder="Example: Python, SQL, Data Structures",
        max_chars=80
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
    submitted = st.form_submit_button("Generate Questions", type="primary")

if submitted:
    if not topic.strip():
        st.session_state.questions = None
        st.warning("Please enter a technical topic.")

    else:
        try:
            with st.spinner("Preparing your questions..."):
                questions = generate_response(
                    topic.strip(), difficulty, num_questions
                )

        except (ValueError, RuntimeError) as error:
            st.session_state.questions = None
            st.error(str(error))

        else:
            st.session_state.questions = questions
            st.session_state.evaluations = {}
            st.session_state.batch = st.session_state.get("batch", 0) + 1
            st.session_state.session_id = None

            try:
                session_id = save_session(topic.strip(), difficulty, questions)
                st.session_state.session_id = session_id
                st.success("Questions generated and saved successfully!")
                st.caption(f"Session ID: {session_id}")
            except PyMongoError as error:
                st.error(f"Questions generated, but not saved: {error}")

if st.session_state.get("questions"):
    st.divider()
    st.subheader("Your Interview Questions")

    evaluations = st.session_state.evaluations
    batch = st.session_state.batch

    for i, item in enumerate(st.session_state.questions, start=1):
        with st.container(border=True):
            st.markdown(f"**Question {i}**")
            st.write(item["question"])

            answer = st.text_area(
                "Your answer",
                key=f"answer_{batch}_{i}",
                max_chars=MAX_ANSWER_CHARS
            )

            if st.button("Evaluate my answer", key=f"evaluate_{batch}_{i}"):
                evaluations.pop(i, None)
                try:
                    with st.spinner("Checking your answer..."):
                        evaluations[i] = evaluate_answer(
                            item["question"], item["answer"], answer
                        )

                    if st.session_state.get("session_id"):
                        save_evaluation(
                            st.session_state.session_id,
                            i - 1, answer, evaluations[i]
                        )
                        st.success("Answer and score saved.")

                except (ValueError, RuntimeError) as error:
                    st.error(str(error))
                except PyMongoError as error:
                    st.error(f"Score not saved: {error}")

            if i in evaluations:
                result = evaluations[i]
                st.metric("Score", f"{result['score']}/10")
                st.markdown("**What was good**")
                st.write(result["strengths"])
                st.markdown("**What to improve**")
                st.write(result["improvements"])
                st.markdown("**A better answer**")
                st.write(result["better_answer"])

            with st.expander("Show expected answer, example and follow-up"):
                st.markdown("**Expected Answer**")
                st.write(item["answer"])
                st.markdown("**Practical Example**")
                st.write(item["example"])
                st.markdown("**Follow-up Question**")
                st.write(item["follow_up"])