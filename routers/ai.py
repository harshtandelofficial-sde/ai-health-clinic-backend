from fastapi import APIRouter
from pydantic import BaseModel
from ollama import Client

router = APIRouter(
    prefix="/ai",
    tags=["AI"]
)

client = Client(
    host="http://host.docker.internal:11434"
)

class ChatRequest(BaseModel):
    message: str


@router.post("/chat")
def ai_chat(request: ChatRequest):

    response = client.chat(
        model="llama3.2:3b",
        messages=[
            {
                "role": "system",
                "content": "You are a helpful clinic assistant."
            },
            {
                "role": "user",
                "content": request.message
            }
        ]
    )

    return {
        "reply": response.message.content
    }