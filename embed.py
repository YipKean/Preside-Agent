from openai import OpenAI
import math
import json
import hashlib
from pathlib import Path
from chunk import chunk_document

CACHE_PATH = Path("data/chunk_embeddings.json")
MODEL = "text-embedding-3-small"


def main():
    client = OpenAI()
    cache = load_cache()
    new_cache = {}

    for path in sorted(Path("data/raw").glob("*.md")):
        content = path.read_text(encoding="utf-8")
        chunks = chunk_document(content)

        for index, chunk in enumerate(chunks):
            chunk_id = f"{path.name}#{index}"

            new_cache[chunk_id] = get_chunk_embedding(
                client, chunk_id, chunk, path.name, cache
            )

    save_cache(new_cache)

    print(f"Total chunks: {len(new_cache)}")

def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot_product = sum(x * y for x, y in zip(a, b))

    magnitude_a = math.sqrt(sum(x * x for x in a))
    magnitude_b = math.sqrt(sum(y * y for y in b))

    return dot_product / (magnitude_a * magnitude_b)


def generate_hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def load_cache() -> dict:
    if not CACHE_PATH.exists():
        return {}

    return json.loads(CACHE_PATH.read_text(encoding="utf-8"))


def save_cache(cache: dict) -> None:
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(
        json.dumps(cache, indent=2),
        encoding="utf-8"
    )

def get_chunk_embedding(
    client: OpenAI,
    chunk_id: str,
    content: str,
    source: str,
    cache: dict
) -> dict:
    content_hash = generate_hash(content)
    cached = cache.get(chunk_id)

    if cached and cached["hash"] == content_hash and cached["model"] == MODEL:
        print(f"Cache hit: {chunk_id}")
        return cached

    response = client.embeddings.create(
        model=MODEL,
        input=content
    )

    print(f"Cache miss: {chunk_id} | Tokens: {response.usage.total_tokens}")

    return {
        "source": source,
        "content": content,
        "hash": content_hash,
        "model": MODEL,
        "embedding": response.data[0].embedding
    }

if __name__ == "__main__":
    main()