from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import auth, chat

app = FastAPI(
    title="Neuro AI",
    version="1.0.0",
    description="API de asistente IA con memoria y agentes",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # ajusta en producción a tu dominio
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(chat.router)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
