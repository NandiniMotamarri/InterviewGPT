from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

import random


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


def generate_question(vectordb, skills=None):

    # Create search query using detected resume skills
    if skills:

        skill_text = " ".join(skills)

        search_query = (
            f"{skill_text} technical interview questions"
        )

    else:

        search_query = "technical interview questions"


    # Search the interview question PDF
    docs = vectordb.similarity_search(
        search_query,
        k=10
    )


    questions = []


    for doc in docs:

        text = doc.page_content

        # Split text using question marks
        lines = text.split("?")

        for line in lines:

            line = line.strip()

            if len(line) > 10:

                question = line + "?"

                questions.append(question)


    # Remove duplicate questions
    questions = list(set(questions))


    if questions:

        return random.choice(questions)


    return "No suitable interview question found."