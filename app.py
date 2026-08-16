import streamlit as st
import tempfile

from resume_parser import extract_resume_text
from skill_extractor import extract_skills
from rag import generate_questions_from_skills
from evaluator import evaluate_answer


st.set_page_config(
    page_title="InterviewGPT",
    page_icon="🤖",
    layout="wide"
)


st.title("🤖 InterviewGPT")
st.subheader(
    "AI Interview Coach using Resume Analysis + Groq"
)

st.markdown("---")


# =========================================================
# RESUME UPLOAD
# =========================================================

st.header("📄 Upload Resume")

resume = st.file_uploader(
    "Upload Resume PDF",
    type=["pdf"]
)


if resume is not None:

    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    ) as tmp:

        tmp.write(resume.read())
        resume_path = tmp.name


    # Extract resume text
    resume_text = extract_resume_text(
        resume_path
    )


    st.success(
        "Resume Uploaded Successfully"
    )


    # =====================================================
    # RESUME PREVIEW
    # =====================================================

    st.subheader("📋 Resume Preview")

    st.write(
        resume_text[:1500]
    )


    # =====================================================
    # SKILL EXTRACTION
    # =====================================================

    skills = extract_skills(
        resume_text
    )


    st.subheader("🧠 Detected Skills")


    if skills:

        st.write(skills)

        st.success(
            "Skills detected successfully!"
        )


        # =================================================
        # GENERATE QUESTIONS
        # =================================================

        st.markdown("---")

        st.header(
            "🎯 Personalized Interview Questions"
        )


        if st.button(
            "🎯 Generate Interview Questions"
        ):

            with st.spinner(
                "Generating questions based on your skills..."
            ):

                try:

                    questions = (
                        generate_questions_from_skills(
                            skills
                        )
                    )


                    if questions:

                        st.session_state.questions = (
                            questions
                        )

                        st.session_state.current_question = 0

                        st.success(
                            "Interview questions generated successfully!"
                        )

                    else:

                        st.warning(
                            "No questions were generated."
                        )


                except Exception as e:

                    st.error(
                        f"Error generating questions: {e}"
                    )


    else:

        st.warning(
            "No skills detected from the resume."
        )


# =========================================================
# QUESTION DISPLAY
# =========================================================

if "questions" in st.session_state:

    questions = st.session_state.questions

    current = st.session_state.current_question


    st.markdown("---")

    st.header("🎤 Interview Question")


    # Display current question

    st.info(
        f"Question {current + 1} of {len(questions)}\n\n"
        f"{questions[current]}"
    )


    # =====================================================
    # ANSWER
    # =====================================================

    answer = st.text_area(
        "✍️ Enter Your Answer",
        height=200,
        key=f"answer_{current}"
    )


    # =====================================================
    # EVALUATE
    # =====================================================

    if st.button(
        "🤖 Evaluate Answer"
    ):

        if answer.strip() == "":

            st.warning(
                "Please enter an answer first."
            )

        else:

            with st.spinner(
                "AI is evaluating your answer..."
            ):

                try:

                    feedback = evaluate_answer(
                        questions[current],
                        answer
                    )


                    st.markdown("---")

                    st.header(
                        "📊 Interview Evaluation"
                    )


                    st.markdown(
                        feedback
                    )


                    st.success(
                        "Answer evaluated successfully!"
                    )


                except Exception as e:

                    st.error(
                        f"Evaluation error: {e}"
                    )


    # =====================================================
    # NEXT QUESTION
    # =====================================================

    if current < len(questions) - 1:

        if st.button(
            "➡️ Next Question"
        ):

            st.session_state.current_question += 1

            st.rerun()

    else:

        st.success(
            "🎉 You completed all interview questions!"
        )


# =========================================================
# FOOTER
# =========================================================

st.markdown("---")

st.caption(
    "InterviewGPT | Resume Analysis | Skill Extraction | "
    "AI Interview Questions | Answer Evaluation | Groq"
)