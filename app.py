import streamlit as st
import tempfile

from resume_parser import extract_resume_text
from skill_extractor import extract_skills
from rag import create_vector_store, generate_question
from evaluator import evaluate_answer


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="InterviewGPT",
    page_icon="🤖",
    layout="wide"
)


st.title("🤖 InterviewGPT")

st.subheader(
    "AI Interview Coach using RAG + Groq"
)

st.markdown("---")


# =========================================================
# RESUME UPLOAD
# =========================================================

st.header("📄 Upload Resume")


resume = st.file_uploader(
    "Upload Resume PDF",
    type=["pdf"],
    key="resume_uploader"
)


if resume is not None:

    # Save uploaded resume temporarily
    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    ) as tmp:

        tmp.write(resume.getbuffer())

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

        # Store skills
        st.session_state["skills"] = skills


    else:

        st.warning(
            "No skills detected from the resume."
        )


st.markdown("---")


# =========================================================
# INTERVIEW QUESTIONS PDF
# =========================================================

st.header(
    "📚 Upload Interview Questions PDF"
)


interview_pdf = st.file_uploader(
    "Upload Interview Questions PDF",
    type=["pdf"],
    key="interview_pdf_uploader"
)


if interview_pdf is not None:

    # Save interview questions PDF temporarily
    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    ) as tmp:

        tmp.write(
            interview_pdf.getbuffer()
        )

        pdf_path = tmp.name


    st.success(
        "Interview Questions PDF Uploaded Successfully"
    )


    # =====================================================
    # GENERATE QUESTION
    # =====================================================

    if st.button(
        "🎯 Generate Interview Question"
    ):

        with st.spinner(
            "Searching for a suitable interview question..."
        ):

            try:

                # Create RAG vector database
                vectordb = create_vector_store(
                    pdf_path
                )


                # Get skills from resume
                skills = st.session_state.get(
                    "skills",
                    []
                )


                # Generate question using RAG
                question = generate_question(
                    vectordb,
                    skills
                )


                # Store question
                st.session_state["question"] = (
                    question
                )


                st.success(
                    "Interview Question Generated Successfully!"
                )


            except Exception as e:

                st.error(
                    f"Error generating question: {e}"
                )


# =========================================================
# DISPLAY INTERVIEW QUESTION
# =========================================================

if "question" in st.session_state:

    st.markdown("---")

    st.header(
        "🎤 Interview Question"
    )


    st.info(
        st.session_state["question"]
    )


    # =====================================================
    # ANSWER
    # =====================================================

    answer = st.text_area(
        "✍️ Enter Your Answer",
        height=200,
        key="answer"
    )


    # =====================================================
    # EVALUATE ANSWER
    # =====================================================

    if st.button(
        "🤖 Evaluate Answer"
    ):

        if not answer.strip():

            st.warning(
                "Please enter an answer."
            )

        else:

            with st.spinner(
                "AI is evaluating your answer..."
            ):

                try:

                    feedback = evaluate_answer(
                        st.session_state["question"],
                        answer
                    )


                    st.markdown("---")

                    st.header(
                        "📊 Interview Evaluation"
                    )


                    st.markdown(
                        feedback
                    )


                except Exception as e:

                    st.error(
                        f"Evaluation error: {e}"
                    )


# =========================================================
# FOOTER
# =========================================================

st.markdown("---")

st.caption(
    "InterviewGPT | Resume Analysis | "
    "Skill Extraction | RAG | Groq"
)