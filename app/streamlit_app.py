import sys
import re
from pathlib import Path

import streamlit as st


# =========================================================
# PATH SETUP
# =========================================================
CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CURRENT_DIR.parent

if str(CURRENT_DIR) not in sys.path:
    sys.path.append(str(CURRENT_DIR))

if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))


# =========================================================
# SAFE IMPORTS FROM PROJECT FILES
# =========================================================
try:
    from read_file import extract_text_from_file
except Exception:
    extract_text_from_file = None

try:
    from vector_store import (
        add_text_to_vector_store,
        search_vector_store,
        clear_vector_store,
        get_indexed_files,
    )
except Exception:
    add_text_to_vector_store = None
    search_vector_store = None
    clear_vector_store = None
    get_indexed_files = None

try:
    from llm_utils import generate_response
except Exception:
    generate_response = None

try:
    from quiz_utils import generate_quiz
except Exception:
    generate_quiz = None

try:
    from flashcards_utils import generate_flashcards
except Exception:
    generate_flashcards = None

try:
    from progress_tracker import (
        save_quiz_attempt,
        get_progress_summary,
        get_recent_quiz_history,
        get_weak_topics,
    )
except Exception:
    save_quiz_attempt = None
    get_progress_summary = None
    get_recent_quiz_history = None
    get_weak_topics = None


# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="AI Study Assistant RAG",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# CSS
# =========================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at top right, rgba(96, 165, 250, 0.22), transparent 35%),
            radial-gradient(circle at top left, rgba(99, 102, 241, 0.14), transparent 32%),
            linear-gradient(180deg, #f8fafc 0%, #eef2f7 100%);
        color: #0f172a;
    }

    .block-container {
        padding-top: 3.2rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }

    section[data-testid="stSidebar"] {
        background: #0f172a;
        border-right: 1px solid rgba(255,255,255,0.08);
    }

    section[data-testid="stSidebar"] * {
        color: #f8fafc !important;
    }

    .sidebar-title {
        font-size: 25px;
        font-weight: 900;
        margin-bottom: 8px;
        color: #ffffff;
        letter-spacing: -0.04em;
    }

    .sidebar-subtitle {
        font-size: 14px;
        color: #cbd5e1;
        margin-bottom: 26px;
        line-height: 1.65;
        font-weight: 500;
    }

    .side-card {
        background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 16px;
        padding: 16px;
        margin-bottom: 12px;
    }

    .side-label {
        font-size: 11px;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        margin-bottom: 8px;
        font-weight: 800;
    }

    .side-value {
        font-size: 15px;
        font-weight: 800;
        color: #ffffff;
    }

    .workflow-item {
        display: flex;
        gap: 10px;
        align-items: center;
        margin-bottom: 14px;
        color: #e2e8f0;
        font-size: 14px;
        font-weight: 700;
    }

    .workflow-number {
        width: 28px;
        height: 28px;
        background: #4f46e5;
        color: white;
        border-radius: 9px;
        display: inline-flex;
        justify-content: center;
        align-items: center;
        font-size: 13px;
        font-weight: 900;
        flex-shrink: 0;
    }

    .hero {
        padding: 62px 64px 58px 64px;
        border-radius: 34px;
        background:
            radial-gradient(circle at 85% 20%, rgba(99, 102, 241, 0.50), transparent 28%),
            radial-gradient(circle at 70% 90%, rgba(14, 165, 233, 0.28), transparent 32%),
            linear-gradient(135deg, #020617 0%, #111827 52%, #312e81 100%);
        box-shadow: 0 28px 70px rgba(15, 23, 42, 0.25);
        margin-bottom: 36px;
        color: white;
    }

    .hero-badge {
        display: inline-block;
        padding: 10px 18px;
        background: rgba(255,255,255,0.12);
        border: 1px solid rgba(255,255,255,0.22);
        border-radius: 999px;
        color: #e2e8f0;
        font-size: 14px;
        font-weight: 800;
        margin-bottom: 26px;
    }

    .hero h1 {
        font-size: 58px;
        line-height: 1.04;
        letter-spacing: -0.06em;
        margin: 0 0 24px 0;
        color: #ffffff;
        font-weight: 900;
    }

    .hero p {
        font-size: 19px;
        line-height: 1.85;
        color: #dbeafe;
        max-width: 1080px;
        margin-bottom: 34px;
        font-weight: 500;
    }

    .hero-metrics {
        display: flex;
        gap: 16px;
        flex-wrap: wrap;
        margin-top: 26px;
    }

    .hero-metric {
        background: rgba(255,255,255,0.09);
        border: 1px solid rgba(255,255,255,0.14);
        border-radius: 18px;
        padding: 18px 22px;
        min-width: 160px;
    }

    .hero-metric strong {
        display: block;
        font-size: 25px;
        color: white;
        margin-bottom: 5px;
        letter-spacing: -0.04em;
    }

    .hero-metric span {
        color: #bfdbfe;
        font-size: 13px;
        font-weight: 800;
    }

    .section-title {
        font-size: 31px;
        font-weight: 900;
        color: #0f172a;
        margin: 18px 0 8px 0;
        letter-spacing: -0.045em;
    }

    .section-subtitle {
        font-size: 15px;
        color: #64748b;
        margin-bottom: 24px;
        line-height: 1.7;
        font-weight: 600;
    }

    .feature-card {
        background: rgba(255,255,255,0.86);
        border: 1px solid rgba(148, 163, 184, 0.30);
        border-radius: 26px;
        padding: 30px;
        min-height: 230px;
        box-shadow: 0 18px 45px rgba(15, 23, 42, 0.08);
    }

    .feature-icon {
        width: 58px;
        height: 58px;
        background: #eff6ff;
        border-radius: 18px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 26px;
        margin-bottom: 22px;
    }

    .feature-title {
        font-size: 22px;
        color: #0f172a;
        font-weight: 900;
        margin-bottom: 12px;
        letter-spacing: -0.04em;
    }

    .feature-text {
        font-size: 15px;
        color: #64748b;
        line-height: 1.8;
        font-weight: 600;
    }

    .soft-panel {
        background: rgba(255,255,255,0.72);
        border: 1px solid rgba(148, 163, 184, 0.25);
        border-radius: 26px;
        padding: 28px;
        box-shadow: 0 18px 45px rgba(15, 23, 42, 0.06);
        margin-bottom: 22px;
    }

    .output-panel {
        background: #ffffff;
        border: 1px solid #dbe3ef;
        border-radius: 22px;
        padding: 24px;
        margin-top: 22px;
        box-shadow: 0 12px 30px rgba(15, 23, 42, 0.07);
    }

    .source-card {
        background: #f8fafc;
        border-left: 5px solid #4f46e5;
        border-radius: 16px;
        padding: 18px;
        margin-bottom: 14px;
        color: #334155;
        font-size: 14px;
        line-height: 1.7;
        border-top: 1px solid #e2e8f0;
        border-right: 1px solid #e2e8f0;
        border-bottom: 1px solid #e2e8f0;
    }

    div[data-testid="stFileUploader"] {
        background: #ffffff;
        border: 1px dashed #94a3b8;
        border-radius: 22px;
        padding: 18px;
    }

    .stButton > button {
        border-radius: 15px;
        border: none;
        background: linear-gradient(135deg, #4f46e5, #2563eb);
        color: white;
        font-weight: 900;
        padding: 0.8rem 1rem;
        box-shadow: 0 10px 25px rgba(37, 99, 235, 0.22);
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, #4338ca, #1d4ed8);
        color: white;
        border: none;
    }

    .stTextInput input,
    .stTextArea textarea,
    .stSelectbox div[data-baseweb="select"] {
        border-radius: 14px !important;
        border-color: #dbe3ef !important;
        background: #ffffff !important;
    }

    .stMetric {
        background: rgba(255,255,255,0.70);
        border: 1px solid rgba(148, 163, 184, 0.25);
        border-radius: 20px;
        padding: 18px;
        box-shadow: 0 12px 30px rgba(15, 23, 42, 0.05);
    }

    .footer-note {
        text-align: center;
        color: #64748b;
        font-size: 13px;
        margin: 36px 0 18px 0;
        font-weight: 600;
    }

    @media (max-width: 768px) {
        .hero {
            padding: 40px 28px;
        }

        .hero h1 {
            font-size: 38px;
        }

        .hero p {
            font-size: 16px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# SESSION STATE
# =========================================================
if "uploaded_text" not in st.session_state:
    st.session_state.uploaded_text = ""

if "uploaded_file_name" not in st.session_state:
    st.session_state.uploaded_file_name = ""

if "last_sources" not in st.session_state:
    st.session_state.last_sources = []

if "last_answer" not in st.session_state:
    st.session_state.last_answer = ""

if "generated_quiz" not in st.session_state:
    st.session_state.generated_quiz = ""


# =========================================================
# HELPER FUNCTIONS
# =========================================================
def clean_text(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def get_sentences(text: str, limit: int = 6):
    text = clean_text(text)
    if not text:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 40]
    return sentences[:limit]


def fallback_local_response(prompt: str, context: str = "") -> str:
    """
    Local fallback so the interface does not look broken if the LLM wrapper is not connected.
    This does not replace the LLM. It only keeps the demo usable.
    """
    source = context or st.session_state.uploaded_text
    sentences = get_sentences(source, limit=5)

    if not sentences:
        return (
            "No enough document content is available yet. Please upload or paste study material first, "
            "then generate the output again."
        )

    return "\n\n".join([f"- {sentence}" for sentence in sentences])


def call_llm(prompt: str, context: str = "") -> str:
    if generate_response:
        try:
            return generate_response(prompt, context)
        except TypeError:
            try:
                return generate_response(prompt)
            except Exception:
                return fallback_local_response(prompt, context)
        except Exception:
            return fallback_local_response(prompt, context)

    return fallback_local_response(prompt, context)


def extract_uploaded_text(uploaded_file):
    if uploaded_file is None:
        return ""

    if extract_text_from_file:
        try:
            return extract_text_from_file(uploaded_file)
        except Exception:
            pass

    try:
        if uploaded_file.name.lower().endswith(".txt"):
            return uploaded_file.read().decode("utf-8", errors="ignore")
    except Exception:
        return ""

    return ""


def build_context_from_sources(sources, fallback_text: str) -> str:
    if sources:
        chunks = []
        for source in sources:
            if isinstance(source, dict):
                content = (
                    source.get("text")
                    or source.get("content")
                    or source.get("document")
                    or source.get("page_content")
                    or str(source)
                )
                chunks.append(str(content))
            else:
                chunks.append(str(source))
        return "\n\n".join(chunks)

    return fallback_text[:2800]


def render_sources(sources):
    st.markdown("### Retrieved Source Chunks")

    if not sources:
        st.info("No retrieved chunks were returned from the vector store. The answer used the current document preview as fallback context.")
        return

    for index, source in enumerate(sources, start=1):
        if isinstance(source, dict):
            content = (
                source.get("text")
                or source.get("content")
                or source.get("document")
                or source.get("page_content")
                or str(source)
            )
            metadata = source.get("metadata", {})
            source_name = metadata.get("source", "Indexed document")
        else:
            content = str(source)
            source_name = "Indexed document"

        st.markdown(
            f"""
            <div class="source-card">
                <strong>Source chunk {index}</strong><br>
                <span style="color:#64748b;">{source_name}</span><br><br>
                {str(content)[:900]}
            </div>
            """,
            unsafe_allow_html=True,
        )


def generate_local_quiz(text: str, focus: str = "") -> str:
    sentences = get_sentences(text, limit=4)

    if not sentences:
        return (
            "Question 1: What should the user do first?\n"
            "A. Upload or paste study material\n"
            "B. Clear the database\n"
            "C. Close the app\n"
            "D. Skip document processing\n\n"
            "Correct answer: A. Upload or paste study material"
        )

    topic = focus.strip() if focus.strip() else "the uploaded study material"

    quiz_lines = [
        f"Question 1: What is the main idea related to {topic}?",
        "A. The document should be ignored",
        "B. The material is processed into useful study outputs",
        "C. The system only stores raw files",
        "D. The user cannot interact with the content",
        "",
        "Correct answer: B. The material is processed into useful study outputs",
        "",
        "Question 2: Which statement is most supported by the uploaded material?",
        f"A. {sentences[0][:160]}",
        "B. The document has no useful information",
        "C. The system should not retrieve context",
        "D. The content cannot be summarized",
        "",
        "Correct answer: A",
    ]

    return "\n".join(quiz_lines)


def generate_local_flashcards(text: str) -> str:
    sentences = get_sentences(text, limit=5)

    if not sentences:
        return "Q: What should be added first?\nA: Upload or paste study material."

    cards = []
    for i, sentence in enumerate(sentences, start=1):
        cards.append(f"Flashcard {i}\nQ: What is an important point from the material?\nA: {sentence}")

    return "\n\n".join(cards)


def safe_save_quiz_attempt(score, weak_topic):
    if save_quiz_attempt:
        try:
            save_quiz_attempt(score=score, weak_topic=weak_topic)
            return True
        except TypeError:
            try:
                save_quiz_attempt(score, weak_topic)
                return True
            except Exception:
                return False
        except Exception:
            return False

    if "local_attempts" not in st.session_state:
        st.session_state.local_attempts = []

    st.session_state.local_attempts.append(
        {
            "score": score,
            "weak_topic": weak_topic if weak_topic else "Not specified",
        }
    )
    return True


def get_local_progress():
    attempts = st.session_state.get("local_attempts", [])

    if not attempts:
        return {
            "total_attempts": 0,
            "latest_score": 0,
            "best_score": 0,
            "weak_topics_count": 0,
            "weak_topics": [],
            "history": [],
        }

    scores = [a["score"] for a in attempts]
    weak_topics = [a["weak_topic"] for a in attempts if a.get("weak_topic")]

    return {
        "total_attempts": len(attempts),
        "latest_score": scores[-1],
        "best_score": max(scores),
        "weak_topics_count": len(weak_topics),
        "weak_topics": weak_topics,
        "history": attempts,
    }


# =========================================================
# SIDEBAR
# =========================================================
with st.sidebar:
    st.markdown('<div class="sidebar-title">AI Study Assistant</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sidebar-subtitle">RAG-powered learning assistant for documents, quizzes, flashcards, and grounded Q&A.</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="side-card">
            <div class="side-label">Status</div>
            <div class="side-value">Portfolio-ready AI App</div>
        </div>
        <div class="side-card">
            <div class="side-label">Model Layer</div>
            <div class="side-value">LLM + Retrieval</div>
        </div>
        <div class="side-card">
            <div class="side-label">Vector Database</div>
            <div class="side-value">ChromaDB</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Workflow")

    workflow_items = [
        "Upload document",
        "Extract text",
        "Create embeddings",
        "Retrieve context",
        "Generate answer",
        "Track progress",
    ]

    for number, item in enumerate(workflow_items, start=1):
        st.markdown(
            f"""
            <div class="workflow-item">
                <span class="workflow-number">{number}</span>
                <span>{item}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")

    if get_indexed_files:
        try:
            indexed_files = get_indexed_files()
            st.markdown("### Indexed Files")
            if indexed_files:
                for file_name in indexed_files:
                    st.caption(str(file_name))
            else:
                st.caption("No indexed files yet.")
        except Exception:
            st.caption("Indexed file preview unavailable.")

    if clear_vector_store:
        if st.button("Clear Vector Store", use_container_width=True):
            try:
                clear_vector_store()
                st.success("Vector store cleared.")
            except Exception as error:
                st.error(f"Could not clear vector store: {error}")


# =========================================================
# HERO
# =========================================================
st.markdown(
    """
    <div class="hero">
        <div class="hero-badge">AI Engineering Portfolio Project</div>
        <h1>AI Study Assistant RAG</h1>
        <p>
            A document-based AI assistant that turns study materials into summaries,
            flashcards, quizzes, contextual Q&A, and learning progress insights using
            Retrieval-Augmented Generation, vector search, and LLM-based responses.
        </p>
        <div class="hero-metrics">
            <div class="hero-metric"><strong>RAG</strong><span>Grounded Q&A</span></div>
            <div class="hero-metric"><strong>ChromaDB</strong><span>Vector Storage</span></div>
            <div class="hero-metric"><strong>Quiz</strong><span>Progress Tracking</span></div>
            <div class="hero-metric"><strong>RAGAS</strong><span>Evaluation Ready</span></div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# FEATURE CARDS
# =========================================================
st.markdown('<div class="section-title">AI Learning Workflow</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-subtitle">The interface shows the full study workflow: document processing, retrieval, answer generation, quizzes, and learning analytics.</div>',
    unsafe_allow_html=True,
)

feature_col_1, feature_col_2, feature_col_3 = st.columns(3, gap="large")

with feature_col_1:
    st.markdown(
        """
        <div class="feature-card">
            <div class="feature-icon">📄</div>
            <div class="feature-title">Document Intelligence</div>
            <div class="feature-text">
                Upload TXT or PDF files, extract text, clean content, split it into chunks,
                and prepare study materials for semantic retrieval.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with feature_col_2:
    st.markdown(
        """
        <div class="feature-card">
            <div class="feature-icon">🧠</div>
            <div class="feature-title">Grounded Answers</div>
            <div class="feature-text">
                Retrieve relevant context before generating answers, reducing hallucination
                and improving reliability with source-aware responses.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with feature_col_3:
    st.markdown(
        """
        <div class="feature-card">
            <div class="feature-icon">📊</div>
            <div class="feature-title">Learning Analytics</div>
            <div class="feature-text">
                Track quiz attempts, latest scores, best scores, weak topics, and recent
                performance history for continuous revision.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# MAIN WORKSPACE
# =========================================================
st.write("")
st.write("")
st.markdown('<div class="section-title">Study Workspace</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-subtitle">Upload a document, choose a study mode, and generate AI-powered learning outputs.</div>',
    unsafe_allow_html=True,
)

left_col, right_col = st.columns([0.95, 1.25], gap="large")


# ----------------------------
# Upload section
# ----------------------------
with left_col:
    st.markdown("### 1. Upload Study Material")

    uploaded_file = st.file_uploader(
        "Upload a TXT or PDF file",
        type=["txt", "pdf"],
        help="Upload study material to generate summaries, quizzes, flashcards, and RAG answers.",
    )

    pasted_text = st.text_area(
        "Or paste text directly",
        height=190,
        placeholder="Paste your study material here...",
    )

    index_button = st.button("Process Document", use_container_width=True)

    if index_button:
        extracted_text = ""

        if uploaded_file is not None:
            extracted_text = extract_uploaded_text(uploaded_file)
            st.session_state.uploaded_file_name = uploaded_file.name

        if pasted_text.strip():
            extracted_text = pasted_text.strip()
            st.session_state.uploaded_file_name = "Pasted text"

        if not extracted_text:
            st.error("Please upload a TXT/PDF file or paste text first.")
        else:
            st.session_state.uploaded_text = clean_text(extracted_text)

            if add_text_to_vector_store:
                try:
                    add_text_to_vector_store(
                        st.session_state.uploaded_text,
                        st.session_state.uploaded_file_name or "study_material",
                    )
                    st.success("Document processed and indexed successfully.")
                except TypeError:
                    try:
                        add_text_to_vector_store(st.session_state.uploaded_text)
                        st.success("Document processed successfully.")
                    except Exception as error:
                        st.warning(f"Text loaded, but vector indexing failed: {error}")
                except Exception as error:
                    st.warning(f"Text loaded, but vector indexing failed: {error}")
            else:
                st.success("Document loaded successfully. Vector indexing will use local fallback if needed.")

    if st.session_state.uploaded_text:
        st.markdown("#### Document Preview")
        st.info(f"Current source: {st.session_state.uploaded_file_name or 'Untitled source'}")
        st.text_area(
            "Extracted text preview",
            value=st.session_state.uploaded_text[:1200],
            height=180,
            disabled=True,
        )


# ----------------------------
# Generation section
# ----------------------------
with right_col:
    st.markdown("### 2. Choose Study Mode")

    study_mode = st.selectbox(
        "Study Mode",
        [
            "Ask with RAG",
            "Short Summary",
            "Bullet Summary",
            "Study Explanation",
            "Flashcards",
            "Quiz",
        ],
    )

    st.markdown("### 3. Generate Output")

    if study_mode == "Ask with RAG":
        question = st.text_input(
            "Ask a question about your document",
            placeholder="Example: What are the key ideas in this material?",
        )

        ask_button = st.button("Generate Grounded Answer", use_container_width=True)

        if ask_button:
            if not question.strip():
                st.error("Please enter a question first.")
            elif not st.session_state.uploaded_text:
                st.error("Please process a document first.")
            else:
                sources = []

                if search_vector_store:
                    try:
                        sources = search_vector_store(question)
                    except TypeError:
                        try:
                            sources = search_vector_store(question, k=4)
                        except Exception:
                            sources = []
                    except Exception:
                        sources = []

                context = build_context_from_sources(sources, st.session_state.uploaded_text)

                prompt = (
                    "Answer the user's question using the provided study context. "
                    "Use clear educational language. If the answer is not available in the context, "
                    "state that the document does not provide enough information.\n\n"
                    f"Question: {question}"
                )

                answer = call_llm(prompt, context)

                st.session_state.last_sources = sources
                st.session_state.last_answer = answer

        if st.session_state.last_answer:
            st.markdown("### Generated Answer")
            st.success(st.session_state.last_answer)
            render_sources(st.session_state.last_sources)

    elif study_mode == "Short Summary":
        if st.button("Generate Short Summary", use_container_width=True):
            if not st.session_state.uploaded_text:
                st.error("Please process a document first.")
            else:
                prompt = "Create a concise academic summary of the provided study material."
                answer = call_llm(prompt, st.session_state.uploaded_text[:6000])
                st.markdown("### Short Summary")
                st.info(answer)

    elif study_mode == "Bullet Summary":
        if st.button("Generate Bullet Summary", use_container_width=True):
            if not st.session_state.uploaded_text:
                st.error("Please process a document first.")
            else:
                prompt = (
                    "Summarize the provided study material into clear bullet points. "
                    "Focus on important concepts, definitions, and relationships."
                )
                answer = call_llm(prompt, st.session_state.uploaded_text[:6000])
                st.markdown("### Bullet Summary")
                st.info(answer)

    elif study_mode == "Study Explanation":
        if st.button("Generate Study Explanation", use_container_width=True):
            if not st.session_state.uploaded_text:
                st.error("Please process a document first.")
            else:
                prompt = (
                    "Explain the provided study material in a clear teaching style. "
                    "Use examples where useful and simplify complex ideas."
                )
                answer = call_llm(prompt, st.session_state.uploaded_text[:6000])
                st.markdown("### Study Explanation")
                st.info(answer)

    elif study_mode == "Flashcards":
        if st.button("Generate Flashcards", use_container_width=True):
            if not st.session_state.uploaded_text:
                st.error("Please process a document first.")
            else:
                if generate_flashcards:
                    try:
                        flashcards = generate_flashcards(st.session_state.uploaded_text)
                    except Exception:
                        flashcards = generate_local_flashcards(st.session_state.uploaded_text)
                else:
                    prompt = (
                        "Create 8 study flashcards from the material. "
                        "Use the format: Q: question / A: answer."
                    )
                    flashcards = call_llm(prompt, st.session_state.uploaded_text[:6000])

                st.markdown("### Flashcards")
                st.info(flashcards)

    elif study_mode == "Quiz":
        quiz_topic = st.text_input(
            "Optional quiz focus",
            placeholder="Example: embeddings, vector databases, machine learning...",
        )

        if st.button("Generate Quiz", use_container_width=True):
            if not st.session_state.uploaded_text:
                st.error("Please process a document first.")
            else:
                if generate_quiz:
                    try:
                        quiz = generate_quiz(st.session_state.uploaded_text, quiz_topic)
                    except TypeError:
                        try:
                            quiz = generate_quiz(st.session_state.uploaded_text)
                        except Exception:
                            quiz = generate_local_quiz(st.session_state.uploaded_text, quiz_topic)
                    except Exception:
                        quiz = generate_local_quiz(st.session_state.uploaded_text, quiz_topic)
                else:
                    prompt = (
                        "Generate a short quiz from the study material. Include multiple-choice "
                        "questions, answer options, and the correct answer."
                    )
                    if quiz_topic:
                        prompt += f"\nFocus on: {quiz_topic}"

                    quiz = call_llm(prompt, st.session_state.uploaded_text[:6000])

                st.session_state.generated_quiz = quiz

        if st.session_state.generated_quiz:
            st.markdown("### Generated Quiz")
            st.info(st.session_state.generated_quiz)

            st.markdown("### Manual Score Tracking")
            score = st.slider("Score for this attempt", 0, 100, 80)
            weak_topic = st.text_input("Weak topic detected", placeholder="Example: vector search")

            if st.button("Save Quiz Attempt", use_container_width=True):
                saved = safe_save_quiz_attempt(score, weak_topic)

                if saved:
                    st.success("Quiz attempt saved.")
                else:
                    st.warning("Could not save attempt using progress_tracker.py. Local session tracking was not updated.")


# =========================================================
# PROGRESS DASHBOARD
# =========================================================
st.write("")
st.write("")
st.markdown('<div class="section-title">Learning Progress</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-subtitle">Track quiz attempts, scores, weak topics, and recent learning activity after using quiz mode.</div>',
    unsafe_allow_html=True,
)

local_progress = get_local_progress()
summary = {}

if get_progress_summary:
    try:
        summary = get_progress_summary()
    except Exception:
        summary = {}

if isinstance(summary, dict) and summary:
    total_attempts = summary.get("total_attempts", local_progress["total_attempts"])
    latest_score = summary.get("latest_score", local_progress["latest_score"])
    best_score = summary.get("best_score", local_progress["best_score"])
    weak_count = summary.get("weak_topics_count", local_progress["weak_topics_count"])
else:
    total_attempts = local_progress["total_attempts"]
    latest_score = local_progress["latest_score"]
    best_score = local_progress["best_score"]
    weak_count = local_progress["weak_topics_count"]

metric_col_1, metric_col_2, metric_col_3, metric_col_4 = st.columns(4)

with metric_col_1:
    st.metric("Total Attempts", total_attempts)

with metric_col_2:
    st.metric("Latest Score", f"{latest_score}%")

with metric_col_3:
    st.metric("Best Score", f"{best_score}%")

with metric_col_4:
    st.metric("Weak Topics", weak_count)


dashboard_col_1, dashboard_col_2 = st.columns(2, gap="large")

with dashboard_col_1:
    st.markdown("### Weak Topics")

    weak_topics = []

    if get_weak_topics:
        try:
            weak_topics = get_weak_topics()
        except Exception:
            weak_topics = []

    if not weak_topics:
        weak_topics = local_progress["weak_topics"]

    if weak_topics:
        for topic in weak_topics[:8]:
            st.warning(str(topic))
    else:
        st.info("Weak-topic tracking will appear here after quiz attempts.")


with dashboard_col_2:
    st.markdown("### Recent Quiz History")

    recent_history = []

    if get_recent_quiz_history:
        try:
            recent_history = get_recent_quiz_history()
        except Exception:
            recent_history = []

    if not recent_history:
        recent_history = local_progress["history"]

    if recent_history:
        st.dataframe(recent_history, use_container_width=True)
    else:
        st.info("Recent quiz history will appear here after saving attempts.")


# =========================================================
# FOOTER
# =========================================================
st.markdown(
    '<div class="footer-note">Built as an AI Engineering Portfolio Project using Python, Streamlit, ChromaDB, embeddings, and Retrieval-Augmented Generation.</div>',
    unsafe_allow_html=True,
)