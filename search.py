"""Step 2: cut sections into chunks, store them in ChromaDB and search."""
import re
import sys

import chromadb

from load_data import BASE, load_sections

CHUNK_SIZE = 800  # characters


def make_chunks():
    chunks = []
    seen = set()

    def add(section, lines):
        text = "\n".join(line for _, line in lines)
        if not text or (section["source"], text) in seen:
            return
        seen.add((section["source"], text))
        chunks.append({
            # The headings are added so each chunk makes sense on its own
            "text": f'{section["category"]} | {section["section"]}\n{text}',
            "metadata": {"source": section["source"], "section": section["section"],
                         "page": lines[0][0]},
        })

    for section in load_sections():
        current = []
        for page, line in section["lines"]:
            new_faq = re.match(r"Q\d+:", line)  # keep each FAQ in its own chunk
            too_big = sum(len(t) for _, t in current) + len(line) > CHUNK_SIZE
            if current and (new_faq or too_big):
                add(section, current)
                current = [] if new_faq else current[-1:]  # one line of overlap
            current.append((page, line))
        add(section, current)
    return chunks


def get_collection():
    client = chromadb.PersistentClient(path=str(BASE / "vector_store"))
    collection = client.get_or_create_collection(
        "finbase", metadata={"hnsw:space": "cosine"})
    if collection.count() == 0:  # build the index only once
        print("Building the search index, please wait...")
        chunks = make_chunks()
        for start in range(0, len(chunks), 100):
            batch = chunks[start:start + 100]
            collection.add(
                ids=[str(start + i) for i in range(len(batch))],
                documents=[c["text"] for c in batch],
                metadatas=[c["metadata"] for c in batch])
        print("Stored", collection.count(), "chunks")
    return collection


def search(question, top_k=4):
    found = get_collection().query(query_texts=[question], n_results=30)
    results, seen = [], set()
    for text, meta, distance in zip(found["documents"][0], found["metadatas"][0],
                                    found["distances"][0]):
        # Many FAQs repeat with only the case label changed, so keep one copy.
        body = text.split("\n", 1)[1]
        faq = re.match(r"Q\d+:\s*([^?]+\?)", body)
        key = " ".join((faq.group(1) if faq else body).split())
        if (meta["source"], key) in seen:
            continue
        seen.add((meta["source"], key))
        results.append({"text": text, "distance": distance, **meta})
        if len(results) == top_k:
            break
    return results


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "What is the foreclosure charge for a personal loan?"
    print("Question:", question)
    for r in search(question):
        print(f'\n--- {r["source"]} | page {r["page"]} | distance {r["distance"]:.2f}')
        print(r["section"])
        print(r["text"][:300])
