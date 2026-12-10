import re
from pathlib import Path


def chunk_document(content: str) -> list[str]:
    chunks = re.split(r"(?m)(?=^### )", content)

    return [
        chunk.strip()
        for chunk in chunks
        if chunk.strip()
    ]


def main():
    for path in sorted(Path("data/raw").glob("*.md")):
        content = path.read_text(encoding="utf-8")
        chunks = chunk_document(content)

        print(f"\n{path.name}: {len(chunks)} chunks")

        for index, chunk in enumerate(chunks):
            print(f"  [{index}] {chunk.splitlines()[0]}")
            print(f"      {len(chunk)} characters")


if __name__ == "__main__":
    main()