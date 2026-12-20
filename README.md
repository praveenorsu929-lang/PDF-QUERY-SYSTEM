# Intelligent PDF Query System

A Streamlit application that lets users upload PDF documents, retrieve relevant passages using embeddings and FAISS similarity search, and ask questions with Google Gemini.

## Features

- Upload one or more PDF files.
- Extract selectable text from each PDF page.
- Split extracted text into overlapping chunks.
- Create a FAISS vector index using Google Generative AI embeddings.
- Retrieve relevant passages for a natural-language question.
- Generate an answer with Gemini using the retrieved passages as context.
- Display source file names and page numbers for retrieved passages.
- Keep the conversation visible during the current Streamlit session.

## Technology stack

- Python
- Streamlit
- pdfplumber
- LangChain text splitter and community vector store
- FAISS
- Google Gemini API
- python-dotenv

## Project structure

```text
pdf-query-system/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── LICENSE
```

## Requirements

- Python 3.10 or newer
- Internet connection for Google Gemini embedding and generation requests
- A Google Gemini API key

## Setup on Windows

1. Install Python and Git.
2. Download or clone this repository.
3. Open Command Prompt in the project folder.
4. Create and activate a virtual environment:

   ```bash
   py -m venv .venv
   .venv\Scripts\activate
   ```

5. Install dependencies:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

6. Create a file named `.env` by copying `.env.example`.
7. Open `.env` and replace the placeholder with your own Gemini API key:

   ```env
   GOOGLE_API_KEY=your_actual_api_key
   ```

8. Start the application:

   ```bash
   streamlit run app.py
   ```

The app normally opens in your browser at `http://localhost:8501`.

## How to use

1. Start the application.
2. In the left sidebar, upload one or more text-based PDF files.
3. Click **Process PDFs** and wait for indexing to finish.
4. Enter a question in the chat box.
5. Read the generated answer and expand **Retrieved document passages** to inspect supporting text and page references.

## Important notes and limitations

- The application currently extracts selectable text. Image-only/scanned PDFs require an OCR step, which is not included.
- Gemini API calls require internet access and may incur usage limits or charges under Google's current API terms.
- Do not upload confidential or sensitive documents unless you are authorized to use the external API.
- The Gemini model and embedding model names may change over time. Update them in `app.py` if Google retires or replaces them.
- Answers are generated from retrieved passages and can still be incorrect. Verify important information against the original PDF.

## API key security

Never commit `.env`, API keys, passwords, or private documents to GitHub. The `.gitignore` file excludes `.env`. If a key is accidentally published, revoke it and create a new one.

## Upload to GitHub

Create an empty repository on GitHub. Then run these commands inside this project folder:

```bash
git init
git add .
git status
git commit -m "Initial commit: PDF Query System"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Replace the remote URL with your own GitHub repository URL.

## Project basis

This repository is an organized, runnable implementation of the PDF Query System described in the supplied mini-project report. The report's source-code section identifies Streamlit, PDF text extraction, LangChain, FAISS, Google Generative AI embeddings, and Gemini-based responses. The implementation here repairs incomplete/inconsistent code from the report and adds setup, configuration, error handling, and GitHub documentation.
