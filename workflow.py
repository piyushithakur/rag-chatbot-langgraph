
import os
from typing import TypedDict

from dotenv import load_dotenv
from groq import Groq
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from langgraph.graph import StateGraph, START, END

load_dotenv()

# Connections
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

qdrant_client = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY")
)

model = SentenceTransformer("all-MiniLM-L6-v2")


# LangGraph state
class ChatState(TypedDict):
    message: str
    retrieved_docs: list[str]
    response: str


# Node 1: Retrieve documents
def retrieve_documents(state: ChatState):

    vector = model.encode(state["message"]).tolist()

    results = qdrant_client.query_points(
        collection_name="my_docs",
        query=vector,
        limit=3,
        with_payload=True
    ).points

    docs = [
        result.payload["text"]
        for result in results
        if result.payload and result.payload.get("text")
    ]

    return {"retrieved_docs": docs}


def generate_answer(state: ChatState):
   
    context = "\n\n".join(state["retrieved_docs"])
    print(context,"++++++++===")
    completion = groq_client.chat.completions.create(
        model="qwen/qwen3.8-27b",
        messages=[
            {
                "role": "system",
                "content": "Answer using only the provided context. If the answer is not in the context, say you don't have enough information."
            },
            {
                "role": "user",
                "content": f"Context:\n{context}\n\nQuestion: {state['message']}"
            }
        ]
    )

    return {
        "response": completion.choices[0].message.content or ""
    }


# Build LangGraph
builder = StateGraph(ChatState)

builder.add_node("retrieve", retrieve_documents)
builder.add_node("generate", generate_answer)

builder.add_edge(START, "retrieve")
builder.add_edge("retrieve", "generate")
builder.add_edge("generate", END)

graph = builder.compile()



