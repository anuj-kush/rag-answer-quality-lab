
from backend.app.services.embeddings import (
    generate_single_embedding
)

text = "Python is a programming language."

embedding = generate_single_embedding(text)

print("Embedding generated successfully!")
print("Vector dimensions:", len(embedding))
print("First five values:", embedding[:5])

assert len(embedding) == 384

print("Real embedding test passed!")
