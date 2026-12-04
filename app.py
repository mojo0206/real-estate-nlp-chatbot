
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from response_generator import ResponseGenerator

app = FastAPI()

# Configure static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Configure templates
templates = Jinja2Templates(directory="templates")

# Initialize the chatbot once when the server starts
chatbot = ResponseGenerator()


class ChatMessage(BaseModel):
    message: str


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


@app.post("/chat")
async def chat(message: ChatMessage):

    result = chatbot.generate_response(message.message)

    return {
        "response": result["answer"],
        "source": result["source"]
    }
