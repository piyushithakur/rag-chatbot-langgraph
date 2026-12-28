from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from workflow import graph

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*",
        "http://127.0.0.1:5500",
        "http://localhost:5500"
        ,"file:///C:/Users/hp/OneDrive/Desktop/LGraph/frontend/index.html"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
def chat(request: ChatRequest):
    if not request.message.strip():
       
       raise HTTPException(
          status_code=400,
          detail="Message cannot be empty"
        )
       
    result = graph.invoke({
        "message": request.message,
        "retrieved_docs": [],
        "response": ""
    })

    return {"response": result["response"]}