# AI Agents

A collection of three standalone AI-powered command-line applications, all built on Google's Gemini API. Each agent lives in its own folder and can be run independently.

| Agent | Folder | What it does |
|---|---|---|
| 📄 PDF Chatbot | `pdf_chatbot/` | Chat with any PDF using Retrieval-Augmented Generation (RAG) |
| 📝 Resume Analyzer | `resume_analyzer/` | Get an AI-powered critique and score for a resume |
| 🗃️ SQL Generator | `sql_generator/` | Turn plain English into SQL queries |

---

## Project Structure

```
AI-Agents/
├── pdf_chatbot/
│   ├── chatbot.py
│   ├── documents/        # Put PDFs you want to chat with here
│   └── chroma_store/      # Local vector DB (auto-generated)
├── resume_analyzer/
│   ├── analyzer.py
│   └── analysis_result.txt  # Saved analysis output (auto-generated)
├── sql_generator/
│   └── generator.py
├── .env                   # Your Gemini API key (you create this)
└── README.md
```

## Prerequisites

- Python 3.9+
- A [Gemini API key](https://aistudio.google.com/apikey)

## Setup

1. **Clone the repo**
   ```bash
   git clone <your-repo-url>
   cd AI-Agents
   ```

2. **Install dependencies**
   ```bash
   pip install google-genai python-dotenv pypdf sentence-transformers chromadb
   ```

3. **Add your API key**

   Create a `.env` file in the **root** of the repository (all three agents load it via `../.env`):
   ```
   GEMINI_API_KEY=your_api_key_here
   ```

---

## 1. PDF Chatbot (`pdf_chatbot/`)

A RAG-based chatbot that lets you ask questions about any PDF document.

**How it works:**
- Extracts text from the PDF with `pypdf`
- Splits the text into overlapping chunks
- Embeds chunks locally using `sentence-transformers` (`all-MiniLM-L6-v2` — no API calls needed for this step)
- Stores embeddings in a persistent `ChromaDB` vector store
- On each question, retrieves the most relevant chunks and asks Gemini to answer using only that context

**Usage:**
```bash
cd pdf_chatbot
# Drop your PDF into the documents/ folder first
python chatbot.py
```
You'll be prompted to enter the PDF filename (with `.pdf` extension), then you can start asking questions. Type `quit` to exit.

> Note: The vector store is cached per PDF, so re-running the chatbot on the same file skips re-processing.

---

## 2. Resume Analyzer (`resume_analyzer/`)

Paste in a resume and get a structured AI critique: strengths, weaknesses, suggestions, and a score out of 10.

**Usage:**
```bash
cd resume_analyzer
python analyzer.py
```
Paste your resume text, then type `DONE` on a new line to submit. You'll be asked if you want to save the result to `analysis_result.txt`.

---

## 3. SQL Generator (`sql_generator/`)

Converts natural language requests into SQL queries against a predefined sample schema (`users`, `products`, `orders`).

**Usage:**
```bash
cd sql_generator
python generator.py
```
Describe what data you want in plain English (e.g. *"show me all users who signed up in the last 30 days"*), and it will generate the SQL query. You can optionally request a plain-English explanation of the generated query. Type `quit` to exit.

> To use this with your own database, update the `DATABASE_SCHEMA` variable in `generator.py`.

---

## Tech Stack

- **[Gemini API](https://ai.google.dev/)** (`google-genai`) — LLM for all three agents
- **[ChromaDB](https://www.trychroma.com/)** — local vector database
- **[Sentence Transformers](https://www.sbert.net/)** — local text embeddings
- **[pypdf](https://pypdf.readthedocs.io/)** — PDF text extraction
- **[python-dotenv](https://pypi.org/project/python-dotenv/)** — environment variable management

## Notes

- All three scripts currently load environment variables from `../.env`, so they're meant to be run from inside their respective folders (e.g. `cd pdf_chatbot && python chatbot.py`).
- None of the agents use a `requirements.txt` yet — see the [Setup](#setup) section for the exact packages to install.
