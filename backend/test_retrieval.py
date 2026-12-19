
from app.services import retrieval


class FakeCollection:

    def count(self):
        return 2

    def query(self, query_embeddings, n_results, include):

        return {
            "ids": [
                [
                    "doc123_chunk_1",
                    "doc123_chunk_2"
                ]
            ],
            "documents": [
                [
                    "Python is a programming language.",
                    "Python is used in machine learning."
                ]
            ],
            "metadatas": [
                [
                    {
                        "document_id": "doc123",
                        "filename": "python_guide.pdf",
                        "chunk_number": 1
                    },
                    {
                        "document_id": "doc123",
                        "filename": "python_guide.pdf",
                        "chunk_number": 2
                    }
                ]
            ],
            "distances": [
                [0.15, 0.25]
            ]
        }


def test_retrieve_relevant_chunks(monkeypatch):

    monkeypatch.setattr(
        retrieval,
        "get_collection",
        lambda: FakeCollection()
    )

    monkeypatch.setattr(
        retrieval,
        "generate_single_embedding",
        lambda question: [0.1, 0.2, 0.3]
    )

    results = retrieval.retrieve_relevant_chunks(
        "What is Python used for?",
        top_k=5
    )

    assert len(results) == 2

    assert results[0]["chunk_id"] == "doc123_chunk_1"

    assert results[0]["source"] == "python_guide.pdf"

    assert results[0]["distance"] == 0.15


def test_empty_question():

    try:
        retrieval.retrieve_relevant_chunks("")

        assert False, "Expected ValueError"

    except ValueError:
        assert True


def test_invalid_top_k():

    try:
        retrieval.retrieve_relevant_chunks(
            "What is Python?",
            top_k=0
        )

        assert False, "Expected ValueError"

    except ValueError:
        assert True


def test_no_documents(monkeypatch):

    class EmptyCollection:

        def count(self):
            return 0

    monkeypatch.setattr(
        retrieval,
        "get_collection",
        lambda: EmptyCollection()
    )

    results = retrieval.retrieve_relevant_chunks(
        "What is Python?"
    )

    assert results == []
