
from pathlib import Path

DOCUMENTS = {
    "python.txt": """
Python is a high-level, interpreted programming language.
It is widely used in web development, automation, data science,
artificial intelligence, and scripting.
Python supports object-oriented and functional programming.
""",

    "django.txt": """
Django is a high-level Python web framework.
It follows the Model-View-Template architecture.
Django includes an ORM, authentication system, admin panel,
and built-in security features.
""",

    "fastapi.txt": """
FastAPI is a modern Python web framework for building APIs.
It uses Python type hints and supports asynchronous programming.
FastAPI automatically generates interactive API documentation
using the OpenAPI specification.
""",

    "flask.txt": """
Flask is a lightweight Python web framework.
It provides routing and request handling with minimal setup.
Developers can extend Flask using third-party packages.
""",

    "mysql.txt": """
MySQL is a relational database management system.
It stores data in tables containing rows and columns.
SQL is used to create, read, update, and delete MySQL records.
""",

    "postgresql.txt": """
PostgreSQL is an open-source relational database system.
It supports transactions, complex queries, indexing,
JSON data, and strong data integrity.
""",

    "mongodb.txt": """
MongoDB is a NoSQL document database.
It stores data in flexible BSON documents.
MongoDB is commonly used in applications that need
flexible schemas and scalable data storage.
""",

    "sql.txt": """
SQL stands for Structured Query Language.
It is used to communicate with relational databases.
Common SQL commands include SELECT, INSERT, UPDATE, and DELETE.
""",

    "html.txt": """
HTML stands for HyperText Markup Language.
It defines the structure and content of web pages.
HTML elements include headings, paragraphs, links, images,
tables, and forms.
""",

    "css.txt": """
CSS stands for Cascading Style Sheets.
It controls the presentation and layout of web pages.
CSS supports colors, fonts, spacing, responsive layouts,
and animations.
""",

    "javascript.txt": """
JavaScript is a programming language used to create
interactive web applications.
It runs in web browsers and also on servers through Node.js.
JavaScript supports asynchronous programming.
""",

    "react.txt": """
React is a JavaScript library for building user interfaces.
It uses reusable components and a declarative programming model.
React applications commonly manage changing data through state.
""",

    "nodejs.txt": """
Node.js is a JavaScript runtime built on the V8 engine.
It allows developers to execute JavaScript outside browsers.
Node.js is commonly used for backend services and APIs.
""",

    "rest_api.txt": """
REST stands for Representational State Transfer.
REST APIs expose resources through HTTP endpoints.
Common HTTP methods include GET, POST, PUT, PATCH, and DELETE.
""",

    "http.txt": """
HTTP stands for Hypertext Transfer Protocol.
It defines communication between clients and web servers.
HTTP status codes include 200 for success,
404 for not found, and 500 for server errors.
""",

    "git.txt": """
Git is a distributed version control system.
It tracks changes in source code and supports collaboration.
Common Git commands include init, add, commit, pull, and push.
""",

    "docker.txt": """
Docker is a platform for containerizing applications.
Containers package application code and dependencies together.
Docker images are used to create and run containers.
""",

    "machine_learning.txt": """
Machine learning is a field of artificial intelligence.
It enables systems to learn patterns from data.
Common approaches include supervised, unsupervised,
and reinforcement learning.
""",

    "deep_learning.txt": """
Deep learning is a subset of machine learning.
It uses neural networks with multiple layers.
Deep learning is applied in image recognition,
speech processing, and natural language processing.
""",

    "rag.txt": """
Retrieval-Augmented Generation combines information retrieval
with large language models.
A RAG system retrieves relevant document chunks
and provides them as context to a language model.
This helps generate answers grounded in external information.
"""
}


def create_documents():
    output_dir = Path(__file__).parent / "sample_documents"
    output_dir.mkdir(parents=True, exist_ok=True)

    for filename, content in DOCUMENTS.items():
        file_path = output_dir / filename
        file_path.write_text(content.strip(), encoding="utf-8")

    print(f"Created {len(DOCUMENTS)} documents.")
    print(f"Location: {output_dir}")


if __name__ == "__main__":
    create_documents()
