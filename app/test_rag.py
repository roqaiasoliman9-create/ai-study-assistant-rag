from vector_store import index_document, search_similar_chunks

text = """
Artificial intelligence is widely used in healthcare, finance, and transportation.
It improves efficiency and accuracy.
AI also introduces challenges such as bias, privacy risks, and explainability issues.
"""

count = index_document(text, source_name="test_doc")
print("Indexed chunks:", count)

results = search_similar_chunks("What are the main AI challenges?")
print(results)