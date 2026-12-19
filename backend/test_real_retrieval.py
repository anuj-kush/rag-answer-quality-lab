
from app.database import initialize_database
from app.services.retrieval import retrieve_relevant_chunks


# Initialize persistent ChromaDB
initialize_database()

# Ask a question
question = "What is Python used for?"

# Retrieve relevant chunks
results = retrieve_relevant_chunks(
    question,
    top_k=5
)

print("\nQuestion:", question)

print("\nRetrieved results:")

for result in results:

    print("\nSource:", result["source"])
    print("Chunk number:", result["chunk_number"])
    print("Distance:", result["distance"])
    print("Content:", result["text"])

assert len(results) > 0

print("\nReal retrieval test passed!")
