import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from evaluation_questions import EVALUATION_QUESTIONS
from vector_store import search_similar_chunks
from llm_utils import answer_with_retrieved_context


load_dotenv()

OUTPUT_PATH = Path("data/evaluation_dataset.json")


def get_client() -> OpenAI:
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY not found in .env file")

    return OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
    )


def build_retrieved_chunks_with_sources(retrieved_results):
    retrieved_chunks_with_sources = []

    for doc, meta, distance in retrieved_results:
        retrieved_chunks_with_sources.append(
            {
                "source": meta.get("source", "Unknown source"),
                "chunk_index": meta.get("chunk_index", "N/A"),
                "text": doc,
            }
        )

    return retrieved_chunks_with_sources


def build_eval_dataset():
    client = get_client()
    eval_rows = []

    for question in EVALUATION_QUESTIONS:
        print(f"Running question: {question}")

        retrieved_results = search_similar_chunks(
            question,
            n_results=4,
            source_name="All Files",
        )

        retrieved_chunks_with_sources = build_retrieved_chunks_with_sources(
            retrieved_results
        )

        contexts = [
            item["text"]
            for item in retrieved_chunks_with_sources
            if item["text"].strip()
        ]

        answer = answer_with_retrieved_context(
            client,
            retrieved_chunks_with_sources,
            question,
        )

        eval_rows.append(
            {
                "question": question,
                "answer": answer,
                "contexts": contexts,
            }
        )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(eval_rows, file, ensure_ascii=False, indent=2)

    print(f"\nEvaluation dataset saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_eval_dataset()