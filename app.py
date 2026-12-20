import os
import streamlit as st
import pdfplumber
import google.generativeai as genai
from dotenv import load_dotenv
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

st.set_page_config(page_title="PDF Query System", page_icon="📚", layout="wide")
st.title("📚 Intelligent PDF Query System")
st.caption("Upload PDF documents, ask questions, and receive answers grounded in their content.")

def extract_pdf_chunks(uploaded_files):
    """Extract text page-by-page and split it into overlapping chunks."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=1200, chunk_overlap=200)
    chunks, metadata = [], []
    for uploaded_file in uploaded_files:
        try:
            with pdfplumber.open(uploaded_file) as pdf:
                for page_number, page in enumerate(pdf.pages, start=1):
                    text = page.extract_text() or ""
                    if text.strip():
                        page_chunks = splitter.split_text(text)
                        chunks.extend(page_chunks)
                        metadata.extend(
                            [{"source": uploaded_file.name, "page": page_number}]
                            for _ in page_chunks
                        )
        except Exception as exc:
            st.error(f"Could not read {uploaded_file.name}: {exc}")
    return chunks, metadata

def build_vector_store(chunks, metadata, api_key):
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/embedding-001",
        google_api_key=api_key,
    )
    return FAISS.from_texts(texts=chunks, embedding=embeddings, metadatas=metadata)

def answer_question(question, vector_store, model):
    matches = vector_store.similarity_search(question, k=5)
    context = "\n\n".join(
        f"[Source: {doc.metadata.get('source', 'PDF')}, page {doc.metadata.get('page', '?')}]\n{doc.page_content}"
        for doc in matches
    )
    prompt = f"""You are a PDF question-answering assistant.
Answer the user's question using only the context below.
If the context does not contain the answer, say that the uploaded documents do not provide enough information.
Do not invent facts. Keep the answer clear and include source file/page references where possible.

CONTEXT:
{context}

QUESTION:
{question}
"""
    response = model.generate_content(prompt)
    return response.text, matches

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    st.warning("Add your Google Gemini API key to a local .env file. See README.md.")
else:
    genai.configure(api_key=api_key)

with st.sidebar:
    st.header("Your Documents")
    uploaded_files = st.file_uploader(
        "Choose one or more PDF files",
        type=["pdf"],
        accept_multiple_files=True,
    )
    process_button = st.button("Process PDFs", type="primary", disabled=not uploaded_files or not api_key)
    if st.button("Clear session"):
        for key in ("vector_store", "processed_names", "messages"):
            st.session_state.pop(key, None)
        st.rerun()

if process_button:
    with st.spinner("Extracting PDF text and creating the search index..."):
        chunks, metadata = extract_pdf_chunks(uploaded_files)
        if not chunks:
            st.error("No selectable text was found. Scanned/image-only PDFs need OCR before they can be queried.")
        else:
            try:
                st.session_state.vector_store = build_vector_store(chunks, metadata, api_key)
                st.session_state.processed_names = [f.name for f in uploaded_files]
                st.session_state.messages = []
                st.success(f"Processed {len(uploaded_files)} PDF(s) into {len(chunks)} text chunks.")
            except Exception as exc:
                st.error(f"Index creation failed: {exc}")

if st.session_state.get("processed_names"):
    st.info("Indexed files: " + ", ".join(st.session_state.processed_names))
else:
    st.info("Upload PDF files in the sidebar and select **Process PDFs** to begin.")

if st.session_state.get("vector_store") is not None:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    for item in st.session_state.messages:
        with st.chat_message(item["role"]):
            st.markdown(item["content"])

    question = st.chat_input("Ask a question about your uploaded PDFs...")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            try:
                model = genai.GenerativeModel("gemini-1.5-flash")
                answer, matches = answer_question(question, st.session_state.vector_store, model)
                st.markdown(answer)
                with st.expander("Retrieved document passages"):
                    for doc in matches:
                        st.markdown(
                            f"**{doc.metadata.get('source', 'PDF')} — page {doc.metadata.get('page', '?')}**"
                        )
                        st.write(doc.page_content)
                st.session_state.messages.append({"role": "assistant", "content": answer})
            except Exception as exc:
                st.error(f"Could not generate an answer: {exc}")
