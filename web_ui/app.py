import traceback
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from pydantic import BaseModel

from copiloto_industrial.agent import root_agent

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
load_dotenv(PROJECT_ROOT / ".env")

APP_NAME = "copiloto_industrial_web"
USER_ID = "operador_local"

session_service = InMemorySessionService()
runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service,
)

app = FastAPI(title="Copiloto Industrial")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


class ChatRequest(BaseModel):
    message: str
    session_id: str = "sessao_padrao"


async def _obter_ou_criar_sessao(session_id: str):
    try:
        session = await session_service.get_session(
            app_name=APP_NAME,
            user_id=USER_ID,
            session_id=session_id,
        )
        if session is None:
            session = await session_service.create_session(
                app_name=APP_NAME,
                user_id=USER_ID,
                session_id=session_id,
            )
        return session
    except Exception as exc:
        traceback.print_exc()
        raise RuntimeError(f"Erro ao gerenciar sessão '{session_id}': {exc}") from exc


@app.get("/")
async def index():
    try:
        return FileResponse(BASE_DIR / "static" / "index.html")
    except Exception as exc:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Erro ao carregar interface: {exc}") from exc


@app.post("/api/chat")
async def chat(req: ChatRequest):
    mensagem = (req.message or "").strip()
    if not mensagem:
        raise HTTPException(status_code=400, detail="A mensagem não pode estar vazia.")

    sessao_id = (req.session_id or "sessao_padrao").strip() or "sessao_padrao"

    try:
        await _obter_ou_criar_sessao(sessao_id)

        content = types.Content(
            role="user",
            parts=[types.Part.from_text(text=mensagem)],
        )

        respostas = []
        async for event in runner.run_async(
            user_id=USER_ID,
            session_id=sessao_id,
            new_message=content,
        ):
            try:
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        texto = getattr(part, "text", None)
                        if texto:
                            respostas.append(texto)
            except AttributeError:
                continue

        texto_final = "\n".join(respostas).strip() or "Sem resposta textual gerada."
        return {"reply": texto_final}
    except HTTPException:
        raise
    except Exception as exc:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Falha ao processar consulta no agente: {exc}") from exc