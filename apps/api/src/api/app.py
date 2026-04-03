# Importaciones base para FastAPI, proveedores LLM y configuración de logging.
from fastapi import FastAPI, Request
from pydantic import BaseModel

from openai import OpenAI
from groq import Groq
from google import genai

from api.core.config import config

import logging

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
# Obtener el logger
logger = logging.getLogger(__name__)

# Función para ejecutar el LLM
def run_llm(provider, model_name, messages, max_tokens=500):
    if provider == "OpenAI":
        client = OpenAI(api_key=config.OPENAI_API_KEY)
    elif provider == "Groq":
        client = Groq(api_key=config.GROQ_API_KEY)
    elif provider == "Google":
        client = genai.Client(api_key=config.GOOGLE_API_KEY)
    else:
        raise ValueError(f"Unknown provider: {provider}")

    if provider == "Google":
        return client.models.generate_content(
            model=model_name,
            contents=[message["content"] for message in messages],
        ).text
    elif provider == "Groq":
        return client.chat.completions.create(
            model=model_name,
            messages=messages,
            max_completion_tokens=max_tokens
        ).choices[0].message.content
    else:
        return client.chat.completions.create(
            model=model_name,
            messages=messages,
            max_completion_tokens=max_tokens,
            reasoning_effort="minimal",
        ).choices[0].message.content
        
# Clase para hacer el request a la API
class ChatRequest(BaseModel):
    provider: str
    model_name: str
    messages: list[dict]

# Clase para hacer el response de la API
class ChatResponse(BaseModel):
    message: str

# Crear la app FastAPI
app = FastAPI()

# Crear el endpoint de chat
@app.post("/chat")
def chat(
    request: Request,
    payload: ChatRequest
) -> ChatResponse:
    logger.info(f"Received chat request: {payload}")
    # Ejecutar el LLM
    result = run_llm(payload.provider, payload.model_name, payload.messages)
    logger.info(f"Received chat response: {result}")
    # Devolver el response de la API
    return ChatResponse(message=result)
