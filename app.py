
import streamlit as st
from llm import generate_response
from database import save_session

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

    submitted = st.form_submit_button(
        "Generate Questions",
        type="primary"
    )

if submitted:
    if not topic.strip():
        st.session_state.questions = None
        st.warning("Please enter a technical topic.")

    else:
        try:
            with st.spinner("Preparing your questions..."):

                questions = generate_response(
                    topic.strip(),
                    difficulty,
                    num_questions
                )

                session_id = save_session(
                    topic.strip(),
                    difficulty,
                    questions
                )

            st.session_state.questions = questions
            st.session_state.session_id = session_id

            st.success("Questions generated and saved successfully!")
            st.caption(f"Session ID: {session_id}")

        except (ValueError, RuntimeError) as error:
            st.error(str(error))

        except Exception:
            st.error(
                "Something went wrong. Please try again."
            )

if st.session_state.get("questions"):
    st.divider()
    st.subheader("Your Interview Questions")

    for i, item in enumerate(
        st.session_state.questions, start=1
    ):
        with st.container(border=True):
            st.markdown(f"**Question {i}**")
            st.write(item["question"])

            st.markdown("**Expected Answer**")
            st.write(item["answer"])

            st.markdown("**Practical Example**")
            st.write(item["example"])

            st.markdown("**Follow-up Question**")
            st.write(item["follow_up"])
