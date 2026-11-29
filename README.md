# AI Study Assistant RAG

**🌐 Live demo: https://ai-study-suleyman.streamlit.app/**

AI Study Assistant RAG is a document-based AI learning assistant built with Python, Streamlit, ChromaDB, Sentence Transformers, and a Groq/OpenAI-compatible LLM API.

The application helps students upload study materials, process documents, generate summaries, create flashcards, generate quizzes, ask contextual questions, view retrieved source chunks, and track learning progress using Retrieval-Augmented Generation.

---

## Project Preview

### Hero Screen

![Hero Screen](assets/screenshots/hero.png)

### AI Learning Workflow

![AI Learning Workflow](assets/screenshots/ai-learning-flow.png)

### Study Workspace

![Study Workspace](assets/screenshots/study-workspace.png)

### Document Processing

![Process Document](assets/screenshots/process-document.png)

### Study Mode Selection

![Study Mode](assets/screenshots/study-mode.png)

### Flashcards Generation

![Flashcards](assets/screenshots/flashcards.png)

### Score Tracking

![Score Tracking](assets/screenshots/score-tracking.png)

---

## Project Overview

This project was built as a practical AI engineering portfolio project, not just a simple text summarizer.

The system allows users to upload TXT or PDF study materials, extract and clean the text, split the content into retrieval-friendly chunks, store the chunks inside a vector database, retrieve relevant context, and generate grounded study outputs using an LLM.

It combines document processing, embeddings, vector search, Retrieval-Augmented Generation, flashcard generation, quiz generation, weak-topic tracking, progress history, and evaluation-ready workflows in one Streamlit application.

---

## Key Features

### Document Processing

* Upload TXT and PDF files
* Extract and clean document text
* Split long documents into smaller chunks
* Prepare content for semantic retrieval
* Store document chunks with source-aware metadata

### Retrieval-Augmented Question Answering

* Ask questions about uploaded study materials
* Retrieve relevant chunks from the vector database
* Generate answers grounded in the uploaded content
* Display retrieved source chunks for transparency
* Reduce hallucination by using document-based context

### Study Modes

* Short summary
* Bullet-point summary
* Study explanation
* Flashcards
* Quiz generation
* Ask mode with RAG

### Flashcards

* Generate concise revision flashcards
* Convert study material into question-and-answer cards
* Support quick review and memorization

### Quiz Generation and Tracking

* Generate quizzes from uploaded content
* Support manual score tracking
* Save quiz attempts
* Track weak topics
* Display recent quiz history

### Learning Progress Dashboard

* Total quiz attempts
* Latest score
* Best score
* Weak-topic count
* Recent quiz history
* Weak-topic records

### Evaluation-Ready Workflow

* Includes evaluation-oriented project structure
* Supports RAGAS-style result tracking
* Stores evaluation data locally for review and future improvement

---

## Tech Stack

* Python
* Streamlit
* ChromaDB
* Sentence Transformers
* Groq API
* OpenAI-compatible client
* Python-dotenv
* JSON-based local storage
* Retrieval-Augmented Generation
* Vector search
* Prompt engineering

---

## Project Architecture

```text
ai-study-assistant-rag/
├── app/
│   ├── __init__.py
│   ├── streamlit_app.py
│   ├── llm_utils.py
│   ├── vector_store.py
│   ├── read_file.py
│   ├── quiz_utils.py
│   ├── flashcards_utils.py
│   ├── progress_tracker.py
│   ├── evaluator.py
│   ├── reranker.py
│   ├── history.py
│   └── history_manager.py
├── assets/
│   └── screenshots/
│       ├── hero.png
│       ├── ai-learning-flow.png
│       ├── study-workspace.png
│       ├── process-document.png
│       ├── study-mode.png
│       ├── flashcards.png
│       └── score-tracking.png
├── data/
│   ├── chroma_db/
│   ├── evaluation_dataset.json
│   ├── history.json
│   ├── quiz_history.json
│   ├── ragas_results.json
│   └── weak_topics.json
├── .streamlit/
│   └── config.toml
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── LICENSE
```

---

## How the System Works

1. The user uploads a TXT or PDF document.
2. The application extracts and cleans the text.
3. The text is split into smaller chunks.
4. Chunks are converted into embeddings.
5. Embeddings are stored in ChromaDB.
6. The user chooses a study mode.
7. For Ask Mode, the system retrieves relevant chunks from the vector store.
8. The LLM generates a grounded answer using the retrieved context.
9. Flashcards, quizzes, summaries, and explanations can be generated from the uploaded material.
10. Quiz scores, weak topics, and progress history are stored locally.

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/roqaiasoliman9-create/ai-study-assistant-rag.git
cd ai-study-assistant-rag
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

For Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create an environment file

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

### 5. Run the application

```bash
streamlit run app/streamlit_app.py
```

---

## Usage

After launching the app, users can:

* Upload TXT or PDF study materials
* Paste study text directly
* Process and index documents
* Generate summaries
* Generate study explanations
* Create flashcards
* Generate quizzes
* Ask questions about uploaded documents
* View retrieved source chunks
* Track quiz scores
* Track weak topics
* Review recent quiz history

---

## Current Capabilities

* TXT and PDF support
* Document preprocessing
* Chunking
* Vector database storage
* Semantic search
* RAG-based contextual Q&A
* Source-aware responses
* Flashcard generation
* Quiz generation
* Weak-topic tracking
* Progress dashboard
* Local JSON-based history
* Evaluation-ready workflow

---

## Future Improvements

* Add user authentication
* Add cloud deployment
* Add export options for flashcards and quiz results
* Add adaptive quizzes based on weak topics
* Add per-topic performance analytics
* Add multilingual support
* Add stronger reranking for retrieved chunks
* Add a production database layer
* Add automated evaluation reports

---

## Why This Project Matters

This project demonstrates practical AI engineering skills including:

* Document preprocessing
* Chunking strategies
* Embeddings
* Vector databases
* Retrieval-Augmented Generation
* Prompt engineering
* LLM integration
* Streamlit application development
* Evaluation workflow
* Local state management
* Progress tracking for educational systems

It is designed as a portfolio-ready project for AI engineering, LLM application development, and RAG-based educational tools.

---

## Author

Built by Ruqaya Suleyman.

---

## License

This project is for educational and portfolio purposes.
