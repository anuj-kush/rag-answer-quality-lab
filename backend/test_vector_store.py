
from app.services import vector_store


class FakeCollection:

    def __init__(self):
        self.data = {}

    def add(self, ids, documents, embeddings, metadatas):
        for i in range(len(ids)):
            if ids[i] in self.data:
                raise ValueError("Duplicate ID")

            self.data[ids[i]] = {
                "document": documents[i],
                "embedding": embeddings[i],
                "metadata": metadatas[i]
            }

    def get(self, where, include):
        matching = [
            (key, value)
            for key, value in self.data.items()
            if value["metadata"]["document_id"]
            == where["document_id"]
        ]

        return {
            "ids": [key for key, _ in matching],
            "documents": [
                value["document"] for _, value in matching
            ],
            "metadatas": [
                value["metadata"] for _, value in matching
            ]
        }

    def count(self):
        return len(self.data)


def test_store_chunks(monkeypatch):

    fake_collection = FakeCollection()

    monkeypatch.setattr(
        vector_store,
        "get_collection",
        lambda: fake_collection
    )

    chunks = [
        {
            "chunk_number": 1,
            "text": "Python is a programming language.",
            "word_count": 5
        },
        {
            "chunk_number": 2,
            "text": "FastAPI is a Python framework.",
            "word_count": 5
        }
    ]

    embeddings = [
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6]
    ]

    result = vector_store.store_chunks(
        "doc123",
        "python_guide.pdf",
        chunks,
        embeddings
    )

    assert result["stored_chunks"] == 2
    assert result["status"] == "stored"
    assert fake_collection.count() == 2


def test_retrieve_document_chunks(monkeypatch):

    fake_collection = FakeCollection()

    monkeypatch.setattr(
        vector_store,
        "get_collection",
        lambda: fake_collection
    )

    chunks = [
        {
            "chunk_number": 1,
            "text": "Python is useful.",
            "word_count": 3
        }
    ]

    embeddings = [[0.1, 0.2, 0.3]]

    vector_store.store_chunks(
        "doc123",
        "python.txt",
        chunks,
        embeddings
    )

    results = vector_store.get_document_chunks("doc123")

    assert len(results["documents"]) == 1
    assert results["documents"][0] == "Python is useful."


def test_empty_chunks():

    try:
        vector_store.store_chunks(
            "doc123",
            "python.txt",
            [],
            []
        )
        assert False, "Expected ValueError"

    except ValueError:
        assert True


def test_mismatched_chunks_and_embeddings():

    chunks = [
        {
            "chunk_number": 1,
            "text": "Python is useful.",
            "word_count": 3
        }
    ]

    embeddings = []

    try:
        vector_store.store_chunks(
            "doc123",
            "python.txt",
            chunks,
            embeddings
        )
        assert False, "Expected ValueError"

    except ValueError:
        assert True
