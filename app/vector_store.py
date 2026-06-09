import os
import chromadb
from sentence_transformers import SentenceTransformer


BASE_DIR = os.path.dirname(os.path.dirname(__file__))
CHROMA_DIR = os.path.join(BASE_DIR, "data", "chroma_db")


embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


def get_chroma_client():
    os.makedirs(CHROMA_DIR, exist_ok=True)
    return chromadb.PersistentClient(path=CHROMA_DIR)


def get_collection():
    client = get_chroma_client()
    collection = client.get_or_create_collection(name="study_assistant_docs")
    return collection


def split_text_for_rag(text, chunk_size=120, overlap=30):
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap

    return chunks


def index_document(text, source_name="uploaded_text"):
    collection = get_collection()
    chunks = split_text_for_rag(text)

    embeddings = embedding_model.encode(chunks).tolist()
    ids = [f"{source_name}_{i}" for i in range(len(chunks))]
    metadatas = [{"source": source_name, "chunk_index": i} for i in range(len(chunks))]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)


def search_similar_chunks(query, n_results=4, source_name=None):
    collection = get_collection()

    query_embedding = embedding_model.encode([query]).tolist()[0]

    query_kwargs = {
        "query_embeddings": [query_embedding],
        "n_results": n_results,
        "include": ["documents", "metadatas", "distances"]
    }

    if source_name and source_name != "All Files":
        query_kwargs["where"] = {"source": source_name}

    results = collection.query(**query_kwargs)

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    combined_results = []
    for doc, meta, distance in zip(documents, metadatas, distances):
        combined_results.append((doc, meta, distance))

    return combined_results

def reset_collection():
    client = get_chroma_client()

    try:
        client.delete_collection(name="study_assistant_docs")
    except Exception:
        pass

    client.get_or_create_collection(name="study_assistant_docs")

def index_multiple_documents(documents: list[tuple[str, str]]):
    """
    documents = [(source_name, text), ...]
    """
    collection = get_collection()
    total_chunks = 0

    for source_name, text in documents:
        chunks = split_text_for_rag(text)

        if not chunks:
            continue

        embeddings = embedding_model.encode(chunks).tolist()
        ids = [f"{source_name}_{i}" for i in range(len(chunks))]
        metadatas = [{"source": source_name, "chunk_index": i} for i in range(len(chunks))]

        collection.add(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas
        )

        total_chunks += len(chunks)

    return total_chunks

def get_all_indexed_sources():
    collection = get_collection()

    data = collection.get(include=["metadatas"])

    metadatas = data.get("metadatas", [])
    sources = []

    for meta in metadatas:
        if meta and "source" in meta:
            sources.append(meta["source"])

    unique_sources = sorted(list(set(sources)))
    return unique_sources


def get_total_chunks_count():
    collection = get_collection()
    data = collection.get()

    ids = data.get("ids", [])
    return len(ids)