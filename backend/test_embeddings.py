
from backend.app.services import embeddings


class FakeEmbeddingModel:
    def encode(self, texts, **kwargs):
        return [
            [0.1, 0.2, 0.3] for _ in texts
        ]


def test_generate_multiple_embeddings(monkeypatch):
    monkeypatch.setattr(
        embeddings,
        "get_embedding_model",
        lambda: FakeEmbeddingModel()
    )

    texts = [
        "Python is a programming language.",
        "FastAPI is a Python framework."
    ]

    embeddings = embeddings.generate_embeddings(texts)

    assert len(embeddings) == 2
    assert len(embeddings[0]) == 3
    assert isinstance(embeddings[0], list)


def test_generate_single_embedding(monkeypatch):
    monkeypatch.setattr(
        embeddings,
        "get_embedding_model",
        lambda: FakeEmbeddingModel()
    )

    embedding = embeddings.generate_single_embedding(
        "Python is useful."
    )

    assert len(embedding) == 3
    assert isinstance(embedding, list)


def test_empty_text_list():
    try:
        embeddings.generate_embeddings([])
        assert False, "Expected ValueError"
    except ValueError:
        assert True


def test_empty_single_text():
    try:
        embeddings.generate_single_embedding("")
        assert False, "Expected ValueError"
    except ValueError:
        assert True
