import ollama

from embedding import query_embedding
from vector_store import search_vectors

MODEL_NAME = "qwen2.5:1.5b"

def generate_response(query):
    try:
        # Step 1: Empty query check (NEW ADD)
        if not query or query.strip() == "":
            return "⚠️ Please enter a valid question."

        # Step 2: Query embedding
        embedding = query_embedding(query)

        # Step 3: FAISS search
        retrieved_chunks = search_vectors(embedding)

        # Step 4: No data found check (NEW IMPROVEMENT)
        if not retrieved_chunks or len(retrieved_chunks) == 0:
            return "❌ No relevant information found in uploaded PDF."

        # Step 5: Context build
        context = "\n".join(retrieved_chunks)

        # Step 6: Safe prompt
        prompt = f"""
You are a helpful college assistant chatbot.

Use ONLY the context below to answer.

Context:
{context}

Question:
{query}

If answer is not in context, say "Not found in document".

Answer:
"""

        # Step 7: LLM call (Ollama)
        response = ollama.chat(
            model=MODEL_NAME,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        return response['message']['content']

    except Exception as e:
        return f"⚠️ System Error: {str(e)}"