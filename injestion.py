import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer

def extract_text(file_path):

    with open(file_path, "r", encoding="utf-8") as file:
        text = file.read()

    return text


text = extract_text("sample.txt")
print(text)

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size = 500,
    chunk_overlap = 150
)
chunks = text_splitter.split_text(text)

print("Recursive_chunks:", len(chunks))
print(chunks[0])


model = SentenceTransformer("all-MiniLM-L6-v2")

embeddings = model.encode(
    chunks,
    convert_to_numpy=True,
    show_progress_bar=True
)

print("\nTotal chunks:", len(chunks))
print("Total embeddings:", len(embeddings))

print("\nFirst embedding:")
print(embeddings[0])

print("\nEmbedding dimensions:", len(embeddings[0]))


load_dotenv()

client = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY"),
)

collection_name = "my_docs"

# if not client.collection_exists(collection_name):
#     client.create_collection(
#         collection_name=collection_name,
#         vectors_config=VectorParams(
#             size=embeddings.shape[1],   
#             distance=Distance.COSINE,
#         ),
#     )

client.upload_collection(
    collection_name=collection_name,
    vectors=embeddings,
    payload=[
        {"text": chunk, "chunk_index": i, "source": "sample.txt"}
        for i, chunk in enumerate(chunks)
    ],
    ids=range(len(chunks)),
    batch_size=256,
)

print("Stored points:", client.count(collection_name).count)