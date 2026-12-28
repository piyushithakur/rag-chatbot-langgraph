
import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

load_dotenv()

client = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY")
)

model = SentenceTransformer("all-MiniLM-L6-v2")


def retrieve_my_docs(question):

    question_vector = model.encode(question).tolist()

    results = client.query_points(
        collection_name="my_docs",
        query=question_vector,
        limit=3,  
        with_payload=True
    ).points

    for i, result in enumerate(results, start=1):
        print(f"\nRESULT {i}")
        print("ID:", result.id)
        print("Score:", result.score)
        print("Text:", result.payload.get("text"))

    return results


question = "What is RAG?"

retrieve_my_docs(question)

