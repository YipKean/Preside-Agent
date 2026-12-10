from openai import OpenAI
from embed import load_cache, cosine_similarity, MODEL

def main():
    question = input("Question: ")
    results = search(question)

    for score, chunk_id, chunk in results:
        print(f"\n{score:.4f} | {chunk_id}")
        print(chunk["content"][:200])

def search(question: str, top_k: int = 3) -> list[tuple]:
    client = OpenAI()
    cache = load_cache()

    if not cache:
        raise ValueError("No embeddings found. Run embed.py first.")

    response = client.embeddings.create(
        model=MODEL,
        input=question
    )

    question_embedding = response.data[0].embedding

    results = []

    for chunk_id, chunk in cache.items():
        score = cosine_similarity(
            question_embedding,
            chunk["embedding"]
        )

        results.append((score, chunk_id, chunk))


    for score, chunk_id, chunk in sorted(results, reverse=True)[:top_k]:
        return sorted(results, reverse=True)[:top_k]

if __name__ == "__main__":
    main()