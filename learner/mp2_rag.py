"""MP2 · Mini-RAG — Starter Template
====================================

You'll build a complete RAG pipeline over the Sherlock Holmes corpus in this
file. Fill in every TODO. The reference solution is ~250 lines, but yours can
be shorter or longer — what matters is that it works end-to-end.

Pipeline you're building:
    corpus/*.txt  →  chunks  →  embeddings  →  Qdrant
                                                  ↓
                              question  →  retrieve  →  answer + citations

Run sequence (once you've filled in the TODOs):
    pip install -r requirements.txt
    source .env                 # exports your OpenAI + Qdrant credentials
    python mp2_rag.py ingest    # builds the collection (run once)
    python mp2_rag.py ask       # interactive Q&A loop
    python mp2_rag.py validate  # runs against data/predefined_questions.jsonl

Tip: get the CORE pipeline working FIRST (Steps 1-7 below), THEN come back to
polish and add your 3 questions. Don't try to perfect each step before moving
on — you'll learn more from a rough end-to-end loop than a polished half.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import uuid
import hashlib
import datetime
from pathlib import Path
from typing import Any

from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
#from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels


# ─── Configuration ──────────────────────────────────────────────────────

CORPUS_DIR        = Path(__file__).parent / "corpus"
DATA_DIR          = Path(__file__).parent / "data"
COLLECTION_NAME   = "mp2_sherlock"
EMBEDDING_MODEL   = "text-embedding-3-small"
EMBEDDING_DIM     = 1536
CHAT_MODEL        = "gpt-4o-mini"
TARGET_CHUNK_SIZE = 500   # characters
CHUNK_OVERLAP     = 80    # characters
K_VALUE           = 5 #Top K chunks

openai_client = OpenAI()
qdrant = QdrantClient(
    url=os.environ["QDRANT_URL"],
    api_key=os.environ.get("QDRANT_API_KEY"),
)


# ─── Step 1: Load the corpus ────────────────────────────────────────────

def load_corpus(corpus_dir: Path) -> list[dict[str, Any]]:
    """Read every .txt file in the corpus directory.

    Returns a list of dicts, each with: source (filename), title (first line),
    and text (full content).

    TODO:
      - Iterate over every *.txt file in corpus_dir (use Path.glob)
      - For each file, read its text and extract the first non-empty line as title
      - Return the list of doc dicts
    """
    # TODO: your code here

    # Raman Code
    docs = []
    for file_path in corpus_dir.glob("*.txt"):
        text = file_path.read_text(encoding="utf-8")
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        title = lines[0] if lines else file_path.stem
        docs.append({
            "source": file_path.name,
            "title": title,
            "text": text,
        })
    return docs
   # raise NotImplementedError("Implement load_corpus")

def enrich_chunks(chunks :str, source, doc_type):
    """Attach metadata to each chunk. chunk_id is deterministic (same input → same id)."""
    enriched = []
    #for i, chunk in enumerate(chunks):
        # Deterministic ID: hash of source + content → same doc always produces same IDs
    chunk_id = hashlib.md5(f"{source}:{chunk}".encode()).hexdigest()[:12]
    enriched.append({
            "text": chunk,
            "source": source,
            "doc_type": doc_type,
            "chunk_idx": i,
            "chunk_id": chunk_id,
            "date": datetime.date.today().isoformat(),
    })
    return enriched

# ─── Step 2: Chunk each document ────────────────────────────────────────
def chunk_recursive(text, target=500, max_size=800):
    """Split at section → paragraph → sentence boundaries.
    Guarantees every chunk ≤ max_size via hard-split fallback."""
    separators = ["\n\n", "\n", ". ", " "]
    chunks = []
    def _split(text, sep_idx=0):
        if len(text) <= target:
            if text.strip():
                chunks.append(text.strip())
            return

        sep = separators[min(sep_idx, len(separators) - 1)]
        parts = text.split(sep)
        current = ""

        for part in parts:
            candidate = current + sep + part if current else part
            if len(candidate) > target and current:
                # Flush current — but enforce max_size
                if len(current) > max_size and sep_idx < len(separators) - 1:
                    _split(current, sep_idx + 1)
                elif len(current) > max_size:
                    # Last-resort hard split at max_size
                    _hard_split(current)
                else:
                    chunks.append(current.strip())
                current = part
            else:
                current = candidate

        if current.strip():
            if len(current) > max_size and sep_idx < len(separators) - 1:
                _split(current, sep_idx + 1)
            elif len(current) > max_size:
                _hard_split(current)
            else:
                chunks.append(current.strip())

    def _hard_split(text):
        """Last resort: split at max_size boundary. Guarantees the size limit."""
        for start in range(0, len(text), max_size):
            piece = text[start:start + max_size].strip()
            if piece:
                chunks.append(piece)

    _split(text)
    return chunks

def chunk_document(doc: dict[str, Any]) -> list[dict[str, Any]]:
    """Split a document into smaller chunks.

    Each chunk should be a dict with: source, title, section, text.

    Approach (your choice):
      - Simple: fixed-size windows (split text into N-character chunks with overlap)
      - Smarter: split on paragraph boundaries (\\n\\n), then pack paragraphs
        into chunks up to TARGET_CHUNK_SIZE characters

    The reference solution uses the smarter approach, plus heuristic
    section-header detection (short lines without terminal punctuation).
    Either approach is acceptable.

    TODO:
      - Pick an approach
      - Implement it
      - Return list of chunk dicts
    """
    # TODO: your code here
    chunks = []
    
    # Use your recursive splitter on the document's full text
    raw_chunks = chunk_recursive(doc["text"], target=TARGET_CHUNK_SIZE, max_size=800)

    source = doc["source"]
    title = doc.get("title", "")
    doc_type = doc.get("doc_type", "txt")
    
    # 2. Enrich each chunk with deterministic IDs and metadata
    enriched_chunks = []
    for i, chunk_text in enumerate(raw_chunks):
        chunk_id = hashlib.md5(f"{source}:{chunk_text}".encode()).hexdigest()[:12]
        enriched_chunks.append({
            "text": chunk_text,
            "source": source,
            "title": title,
            "section": title,
            "doc_type": doc_type,
            "chunk_idx": i,
            "chunk_id": chunk_id,
            "date": datetime.date.today().isoformat(),
        })
    
    return enriched_chunks
#   raise NotImplementedError("Implement chunk_document")


# ─── Step 3: Embed text ─────────────────────────────────────────────────

def embed_texts(texts: list[str]) -> list[list[float]]:
    """Batch-embed a list of texts using OpenAI's embedding model.

    Returns a list of 1536-dim float vectors (same order as inputs).

    TODO:
      - Call openai.embeddings.create with EMBEDDING_MODEL and the texts
      - Extract the embedding vectors from the response
    """
    # TODO: your code here
    
    resp = openai_client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    return [item.embedding for item in resp.data]

    #raise NotImplementedError("Implement embed_texts")


# ─── Step 4: Set up the Qdrant collection ───────────────────────────────

def setup_collection() -> None:
    """Create (or recreate) the Qdrant collection.

    TODO:
      - Use qdrant.recreate_collection
      - VectorParams with EMBEDDING_DIM and Distance.COSINE
    """
    # TODO: your code here
    if not qdrant.collection_exists(COLLECTION_NAME):
        qdrant.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=EMBEDDING_DIM,
                distance=Distance.COSINE,
            ),
        )
        print(f"  Created new collection: {COLLECTION_NAME}")
    else:
        info = qdrant.get_collection(COLLECTION_NAME)
        print(f"  Collection exists: {info.points_count} points already present")
        
#    raise NotImplementedError("Implement setup_collection")


# ─── Step 5: Ingest chunks into Qdrant ──────────────────────────────────

def ingest_chunks(chunks: list[dict[str, Any]]) -> None:
    """Embed every chunk and upsert into Qdrant.

    TODO:
      - Call embed_texts on the chunk texts
      - Build PointStruct objects (id=uuid, vector, payload=chunk dict)
      - qdrant.upsert
    """
    # TODO: your code here
    # 1. Batch-embed all chunk texts at once (embed_texts expects list[str])
    texts = [chunk["text"] for chunk in chunks]
    vectors = embed_texts(texts)

    # 2. Build PointStruct objects
    t0 = time.perf_counter()
    points = []
    for chunk, vec in zip(chunks, vectors):
        point_id = int(chunk["chunk_id"], 16)  # hex string → int
        payload = {k: v for k, v in chunk.items() if k != "text"}
        payload["text"] = chunk["text"]
        points.append(qmodels.PointStruct(id=point_id, vector=vec, payload=payload))

    elapsed = time.perf_counter() - t0
    qdrant.upsert(collection_name=COLLECTION_NAME,
            points=points)
    final_info = qdrant.get_collection(COLLECTION_NAME)
    print(f"✓ Ingested {len(points)} chunks in {elapsed:.1f}s")
    print(f"  Collection now has {final_info.points_count} points (on Qdrant cloud)")
    #raise NotImplementedError("Implement ingest_chunks")


# ─── Step 6: Retrieve ───────────────────────────────────────────────────
import numpy as np
from rank_bm25 import BM25Okapi

_bm25_state: tuple[BM25Okapi, list[dict[str, Any]], dict[str, dict[str, Any]]] | None = None

def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())

def _get_bm25_index() -> tuple[BM25Okapi, list[dict[str, Any]], dict[str, dict[str, Any]]]:
    """Load chunks from Qdrant once and build a matching BM25 index."""
    global _bm25_state
    if _bm25_state is not None:
        return _bm25_state

    chunks_list: list[dict[str, Any]] = []
    chunks_by_id: dict[str, dict[str, Any]] = {}
    offset = None

    while True:
        records, offset = qdrant.scroll(
            collection_name=COLLECTION_NAME,
            limit=250,
            offset=offset,
            with_payload=True,
            with_vectors=False,
        )
        for r in records:
            if r.payload:
                cid = str(r.id)
                payload = dict(r.payload)
                chunks_list.append({"_id": cid, **payload})
                chunks_by_id[cid] = payload
        if offset is None:
            break

    bm25 = BM25Okapi([tokenize(c["text"]) for c in chunks_list])
    _bm25_state = (bm25, chunks_list, chunks_by_id)
    return _bm25_state


def retrieve(query: str, k: int = K_VALUE) -> list[dict[str, Any]]:
    """Retrieve top-k chunks for a query.

    TODO:
      - Embed the query
      - qdrant.search with the query vector, limit=k
      - Return list of chunk dicts (include score for citations)
    """
    # TODO: your code here
    """Retrieve top-k chunks for a query using BM25 + Dense fused by RRF."""
    bm25, all_chunks, chunks_by_id = _get_bm25_index()
    rrf_k = 60
    #fetch_k = k * 3  # Over-fetch candidates so RRF has overlap to fuse
    fetch_k = k  

    # 1. Dense top-K (mapped to string Qdrant IDs)
    query_vec = embed_texts([query])[0]
    dense = qdrant.query_points(COLLECTION_NAME, query=query_vec, limit=fetch_k)
    dense_ids = [str(h.id) for h in dense.points]

    # 2. BM25 top-K (mapped to the exact same string Qdrant IDs)
    scores = bm25.get_scores(tokenize(query))
    top_bm25_indices = np.argsort(scores)[::-1][:fetch_k].tolist()
    bm25_ids = [all_chunks[i]["_id"] for i in top_bm25_indices if scores[i] > 0]

    # 3. RRF fusion (1-based rank)
    rrf: dict[str, float] = {}
    for rank, cid in enumerate(dense_ids, start=1):
        rrf[cid] = rrf.get(cid, 0.0) + 1.0 / (rrf_k + rank)
    for rank, cid in enumerate(bm25_ids, start=1):
        rrf[cid] = rrf.get(cid, 0.0) + 1.0 / (rrf_k + rank)

    # 4. Sort by RRF score, return top-K
    sorted_ids = sorted(rrf, key=rrf.get, reverse=True)[:k]
    return [
        {
            "id": cid,
            "score": rrf[cid],
            "rrf_score": rrf[cid],
            **chunks_by_id[cid],
        }
        for cid in sorted_ids
    ]
    """BM25 + Dense, fused by RRF.
    # Dense top-K
    rrf_k=60
    query_vec=embed_texts([query])[0]
    dense = qdrant.query_points(COLLECTION_NAME, query=query_vec, limit=k)
    dense_ids = [h.id for h in dense.points]

    # BM25 top-K
    scores = bm25.get_scores(tokenize(query))
    bm25_ids = np.argsort(scores)[::-1][:k].tolist()

    # RRF fusion
    rrf = {}
    for rank, idx in enumerate(dense_ids):
        rrf[idx] = rrf.get(idx, 0) + 1 / (rrf_k + rank)
    for rank, idx in enumerate(bm25_ids):
        rrf[idx] = rrf.get(idx, 0) + 1 / (rrf_k + rank)

    # Sort by RRF score, return top-K
    sorted_ids = sorted(rrf, key=rrf.get, reverse=True)[:k]
    return [{"id": i, "rrf_score": rrf[i], **all_chunks[i]} for i in sorted_ids]

    #raise NotImplementedError("Implement retrieve") """


# ─── Step 7: Generate the answer ────────────────────────────────────────

SYSTEM_PROMPT = """You are a helpful assistant answering questions about a small
collection of Sherlock Holmes stories. You will be given the user's question and
several relevant excerpts. Use ONLY the provided excerpts to answer. Try to be as mush helpful and detailed as possible. If the
excerpts don't contain the answer, say so plainly. Cite the source (story title
+ section) in your answer."""


def answer(question: str, k: int = K_VALUE) -> dict[str, Any]:
    """End-to-end: retrieve, format context, call LLM, return result.

    TODO:
      - Call retrieve(question, k=k)
      - Format the retrieved chunks into a context string
        (include "[Source: <title> — <section>]" before each)
      - Call openai.chat.completions.create with SYSTEM_PROMPT and the user message
      - Return dict with: question, answer, citations, latency_ms
    """
    # TODO: your code here
    """Retrieve top-K, build grounded prompt, generate answer."""
    top = retrieve(question, k=k)
    context = "\n\n".join(
        #f"[Chunk {i+1} — {row['source']}]\n{row['text']}"
        f"[Source: {row['title']} — {row['section']}]\n{row['text']}"
        for i, row in enumerate(top)
    )
    # USER: retrieved context (untrusted data) + question
    user = f"<retrieved_context>\n{context}\n</retrieved_context>\n\nQuestion: {question}"

    t0 = time.perf_counter()
    resp = openai_client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[{"role": "system", "content": SYSTEM_PROMPT},
                  {"role": "user", "content": user}],
    )
    latency_ms = round((time.perf_counter() - t0) * 1000,1)
    usage = resp.usage
    cost = (usage.prompt_tokens * 0.15 + usage.completion_tokens * 0.60) / 1_000_000

    return {
        "answer": resp.choices[0].message.content,
        #"sources": [row["source"] for row in top],
        "latency_ms": latency_ms,
        "cost_usd": round(cost, 6),
        "citations": [
            {"source": r["source"], "title": r["title"], "section": r["section"]}
            for r in top
        ],
    }
    #raise NotImplementedError("Implement answer")


# ─── Validation harness (provided — do not modify) ──────────────────────

def validate_against(jsonl_path: Path) -> None:
    questions = [json.loads(line) for line in jsonl_path.read_text().splitlines() if line.strip()]
    print(f"\n  Validating {len(questions)} questions from {jsonl_path.name}…\n")

    hits = 0
    for q in questions:
        result = answer(q["question"], k=K_VALUE)
        cited_sources = {cit["source"] for cit in result["citations"]}
        source_hit = q["expected_source"] in cited_sources

        ans_lower = result["answer"].lower()
        facts_hit = sum(1 for fact in q.get("expected_facts", []) if fact.lower() in ans_lower)
        facts_total = len(q.get("expected_facts", []))

        verdict = "✓" if source_hit else "✗"
        print(f"  {verdict} {q['id']}")
        print(f"      Q: {q['question']}")
        print(f"      Cited: {', '.join(cited_sources)}")
        print(f"      Expected: {q['expected_source']}")
        print(f"      Facts matched: {facts_hit}/{facts_total}")
        print(f"      Latency: {result.get('latency_ms', '?')}ms")
        print()
        if source_hit:
            hits += 1

    print(f"  Source-match: {hits}/{len(questions)}")


# ─── CLI (provided — do not modify) ─────────────────────────────────────

def cmd_ingest() -> None:
    print("→ Loading corpus…")
    docs = load_corpus(CORPUS_DIR)
    print(f"  {len(docs)} documents loaded")

    print("→ Chunking…")
    all_chunks: list[dict[str, Any]] = []
    for doc in docs:
        chunks = chunk_document(doc)
        all_chunks.extend(chunks)
        print(f"  {doc['source']}: {len(chunks)} chunks")

    print(f"→ Total chunks: {len(all_chunks)}")
    print("→ Setting up Qdrant collection…")
    setup_collection()

    print("→ Ingesting…")
    ingest_chunks(all_chunks)
    print("\n✓ Done. Try: python mp2_rag.py ask")


def cmd_ask() -> None:
    print("Mini-RAG over the Sherlock Holmes corpus.")
    print("Type your question. Empty line or Ctrl-C to exit.\n")
    while True:
        try:
            q = input("? ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not q:
            return
        result = answer(q, k=3)
        print(f"\n{result['answer']}\n")
        print("  Sources:")
        for c in result["citations"]:
            print(f"    - {c['title']} — {c['section']}")
        print(f"  Latency: {result.get('latency_ms', '?')}ms\n")


def cmd_validate() -> None:
    validate_against(DATA_DIR / "predefined_questions.jsonl")
    learner_path = DATA_DIR / "learner_questions.jsonl"
    if learner_path.exists():
        first = json.loads(learner_path.read_text().splitlines()[0])
        if not first["question"].startswith("Replace this"):
            validate_against(learner_path)


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)
    cmd = sys.argv[1]
    if cmd == "ingest":   cmd_ingest()
    elif cmd == "ask":    cmd_ask()
    elif cmd == "validate": cmd_validate()
    else:
        print(f"Unknown command: {cmd}\n")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
