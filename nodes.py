from __future__ import annotations
import os
from typing import TypedDict, Dict

from langchain_community.tools import DuckDuckGoSearchRun
from langchain_ollama import OllamaLLM

try:
    from langchain.prompts import PromptTemplate  
except Exception:
    try:
        from langchain import PromptTemplate  
    except Exception:
        PromptTemplate = None 

from langchain_google_community import GmailToolkit
from langchain_google_community.gmail.utils import build_gmail_service
from langchain_google_community._utils import get_google_credentials

from utils import generate_pdf


class State(TypedDict):

    pregunta: str
    correo: str
    resultados_busqueda: str
    respuesta: str
    ruta_pdf: str


def nodo_entrada_validacion(state: State) -> Dict:

    pregunta = (state.get("pregunta") or "").strip()
    correo = (state.get("correo") or "").strip()
    if not pregunta:
        raise ValueError("La pregunta no puede estar vacía")
    if not correo:
        raise ValueError("El correo no puede estar vacío")
    return {"pregunta": pregunta, "correo": correo}


def nodo_busqueda(state: State) -> Dict:

    search_tool = DuckDuckGoSearchRun()
    resultados = search_tool.run(state["pregunta"])
    if not isinstance(resultados, str):
        resultados = str(resultados)
    return {"resultados_busqueda": resultados}


def nodo_generacion(state: State) -> Dict:

    modelo = os.getenv("OLLAMA_MODEL", "gpt-oss:20b-cloud")
    llm = OllamaLLM(model=modelo)

    if PromptTemplate:
        prompt = PromptTemplate.from_template(
            "Genera un resumen conciso en español para la pregunta:\n"
            "{pregunta}\n\nUsa los siguientes resultados de búsqueda como contexto:\n"
            "{resultados}\n\n"
            "Responde en español, con claridad y sin inventar datos."
        )
        try:
            chain = prompt | llm
            respuesta = chain.invoke(
                {"pregunta": state["pregunta"], "resultados": state["resultados_busqueda"]}
            )
        except Exception:
            prompt_text = prompt.format(
                pregunta=state["pregunta"],
                resultados=state["resultados_busqueda"],
            )
            respuesta = llm.invoke(prompt_text)
    else:
        prompt_text = (
            "Genera un resumen conciso en español para la pregunta:\n"
            f"{state['pregunta']}\n\nUsa los siguientes resultados de búsqueda como contexto:\n"
            f"{state['resultados_busqueda']}\n\n"
            "Responde en español, con claridad y sin inventar datos."
        )
        respuesta = llm.invoke(prompt_text)
    if not isinstance(respuesta, str):
        respuesta = str(respuesta)
    return {"respuesta": respuesta}


def nodo_pdf(state: State) -> Dict:

    ruta = generate_pdf(
        pregunta=state["pregunta"],
        resultados=state["resultados_busqueda"],
        respuesta=state["respuesta"],
    )
    return {"ruta_pdf": ruta}


def nodo_envio_correo(state: State) -> Dict:

    asunto = f"Resumen de búsqueda: {state['pregunta'][:80]}"
    cuerpo = state["respuesta"]
    adjunto = state.get("ruta_pdf")

    try:
        credentials = get_google_credentials(
            scopes=["https://www.googleapis.com/auth/gmail.send"],
            client_secrets_file=os.getenv("GOOGLE_CLIENT_SECRETS", "credenciales.json"),
        )
        api_resource = build_gmail_service(credentials)
        toolkit = GmailToolkit(api_resource=api_resource)
        gmail_tools = toolkit.get_tools()
        send_tool = next(tool for tool in gmail_tools if "send" in tool.name.lower())

        payload = {
            "to": state["correo"],
            "subject": asunto,
            "message": cuerpo,
        }

        if adjunto:
            payload["attachments"] = [adjunto]

        send_tool.run(payload)
        print("Resumen enviado por correo (GmailToolkit).")
    except Exception as e:

        print(f"No se pudo enviar con Gmail: {repr(e)}. Simulando envío...")
        print(f"Para: {state['correo']}")
        print(f"Asunto: {asunto}")
        print("Mensaje:")
        print(cuerpo)
        if adjunto:
            print(f"Adjunto simulado: {adjunto}")
    return {}
