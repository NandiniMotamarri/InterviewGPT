import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def generate_questions_from_skills(skills):
    """
    Generate personalized interview questions based on
    the skills extracted from the student's resume.
    """

    if not skills:
        return []

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is not configured."
        )

    client = Groq(api_key=api_key)

    skill_text = ", ".join(skills)

    prompt = f"""
You are an experienced technical interviewer.

A student has the following skills from their resume:

{skill_text}

Generate 8 interview questions specifically based on these skills.

Requirements:
- 3 beginner questions
- 3 intermediate questions
- 2 practical/coding questions
- Questions must be suitable for a college student or fresher.
- Do not provide answers.
- Do not provide explanations.
- Return only the numbered questions.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are an expert technical interviewer."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.7,
        max_tokens=1000
    )

    result = response.choices[0].message.content

    questions = []

    for line in result.split("\n"):

        line = line.strip()

        if not line:
            continue

        # Remove common numbering formats
        if line[0].isdigit():
            if "." in line:
                line = line.split(".", 1)[1].strip()
            elif ")" in line:
                line = line.split(")", 1)[1].strip()

        if len(line) > 10:
            questions.append(line)

    return questions


# Keep this function if you want to use the old RAG PDF
# functionality in the future.

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings


def create_vector_store(pdf_file):

    loader = PyPDFLoader(pdf_file)

    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents(docs)

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vectordb = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings
    )

    return vectordb