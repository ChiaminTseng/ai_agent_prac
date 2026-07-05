from typing import Literal
import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from triage_agent import sales_agent, support_agent, triage


logger = logging.getLogger(__name__)
app = FastAPI(title="Sweet Layers AI Demo")

app.mount("/assets", StaticFiles(directory="assets"), name="assets")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    agent: Literal["sales", "support"]


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/")
async def landing_page():
    return FileResponse("index.html")


@app.get("/index")
async def landing_page_clean():
    return FileResponse("index.html")


@app.get("/index.html")
async def landing_page_html():
    return FileResponse("index.html")


@app.get("/cake")
async def cake_page():
    return FileResponse("cake.html")


@app.get("/cake.html")
async def cake_page_html():
    return FileResponse("cake.html")


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    message = request.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    try:
        decision = (await triage(message)).strip().lower()

        if decision == "support":
            reply = await support_agent(message)
            agent = "support"
        else:
            reply = await sales_agent(message)
            agent = "sales"
    except Exception as exc:
        logger.exception("Chat request failed")
        raise HTTPException(status_code=500, detail="Chat request failed. Check the backend logs.") from exc

    return {"reply": reply, "agent": agent}
