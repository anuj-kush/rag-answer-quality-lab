
import uuid

import chromadb
import pytest

from app.services.vector_store import VectorStore


@pytest.fixture
def vector_store():
    client = chromadb.EphemeralClient()

    collection = client.create_collection(
        name=f"test_{uuid.uuid4().hex}",
        metadata={"hnsw:space": "cosine"}
    )

    store = VectorStore(collection_instance=collection)

    yield store


def test_add_documents(vector_store):
    chunks = ["Python is a programming language."]
    embeddings = [[0.1, 0.2, 0.3]]

    count = vector_store.add_documents(
        "doc1",
        "python.txt",
        chunks,
        embeddings
    )

    assert count == 1
    assert vector_store.count() == 1


def test_add_empty_documents(vector_store):
    count = vector_store.add_documents(
        "doc1",
        "python.txt",
        [],
        []
    )

    assert count == 0
    assert vector_store.count() == 0


def test_mismatched_chunks_and_embeddings(vector_store):
    with pytest.raises(ValueError):
        vector_store.add_documents(
            "doc1",
            "python.txt",
            ["Python is useful.", "Python is popular."],
            [[0.1, 0.2, 0.3]]
        )


def test_search_documents(vector_store):
    vector_store.add_documents(
        "doc1",
        "python.txt",
        ["Python is a programming language."],
        [[0.1, 0.2, 0.3]]
    )

    result = vector_store.search(
        query_embedding=[0.1, 0.2, 0.3],
        top_k=1
    )

    assert len(result["documents"][0]) == 1
    assert result["metadatas"][0][0]["source"] == "python.txt"


def test_search_with_invalid_top_k(vector_store):
    with pytest.raises(ValueError):
        vector_store.search(
            query_embedding=[0.1, 0.2, 0.3],
            top_k=0
        )


def test_delete_document(vector_store):
    vector_store.add_documents(
        "doc1",
        "python.txt",
        ["Python is a programming language."],
        [[0.1, 0.2, 0.3]]
    )

    vector_store.delete_document("doc1")

    assert vector_store.count() == 0
