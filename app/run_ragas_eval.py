import json
import os
from pathlib import Path

from dotenv import load_dotenv
from datasets import Dataset

from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings

from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy
answer_relevancy.strictness = 1
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper


load_dotenv()

DATASET_PATH = Path("data/evaluation_dataset.json")
RESULTS_PATH = Path("data/ragas_results.json")


def load_eval_dataset():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            "Evaluation dataset not found. Run this first: python app/build_eval_dataset.py"
        )

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        rows = json.load(file)

    clean_rows = []

    for row in rows:
        question = row.get("question", "").strip()
        answer = row.get("answer", "").strip()
        contexts = row.get("contexts", [])

        if not question or not answer or not contexts:
            continue

        clean_rows.append(
            {
                "question": question,
                "answer": answer,
                "contexts": contexts,
            }
        )

    if not clean_rows:
        raise ValueError(
            "No valid evaluation rows found. Make sure question, answer, and contexts are not empty."
        )

    return Dataset.from_list(clean_rows)


def get_ragas_llm():
    groq_api_key = os.getenv("GROQ_API_KEY")

    if not groq_api_key:
        raise ValueError("GROQ_API_KEY not found in .env file")

    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0,
        api_key=groq_api_key,
    )

    return LangchainLLMWrapper(llm)


def get_ragas_embeddings():
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    return LangchainEmbeddingsWrapper(embeddings)


def run_evaluation():
    dataset = load_eval_dataset()

    evaluator_llm = get_ragas_llm()
    evaluator_embeddings = get_ragas_embeddings()

    result = evaluate(
        dataset,
        metrics=[
            faithfulness,
            answer_relevancy,
        ],
        llm=evaluator_llm,
        embeddings=evaluator_embeddings,
    )

    print("\nRAGAS Evaluation Results")
    print(result)

    results_df = result.to_pandas()

    results_dict = {
        "faithfulness": float(results_df["faithfulness"].mean()),
        "answer_relevancy": float(results_df["answer_relevancy"].mean()),
    }

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(RESULTS_PATH, "w", encoding="utf-8") as file:
        json.dump(results_dict, file, ensure_ascii=False, indent=2)

    print(f"\nResults saved to: {RESULTS_PATH}")


if __name__ == "__main__":
    run_evaluation()