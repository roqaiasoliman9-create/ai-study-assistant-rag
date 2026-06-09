from sentence_transformers import CrossEncoder


reranker_model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def rerank_chunks(query: str, retrieved_results: list[tuple], top_k: int = 3):
    """
    retrieved_results format:
    [
        (doc, metadata, distance),
        ...
    ]
    """

    if not retrieved_results:
        return []

    pairs = [(query, doc) for doc, meta, distance in retrieved_results]
    scores = reranker_model.predict(pairs)

    reranked = []
    for (doc, meta, distance), score in zip(retrieved_results, scores):
        reranked.append((doc, meta, distance, float(score)))

    reranked.sort(key=lambda x: x[3], reverse=True)

    return reranked[:top_k]