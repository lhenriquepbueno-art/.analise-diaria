from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# No padrão modular, importamos os roteadores da pasta routes
# de forma que cada endpoint fique isolado em seu próprio arquivo
from api.routes.analysis import router as analysis_router

app = FastAPI(title="Trading LLM API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# Acopla a rota de análise ao app principal
app.include_router(analysis_router)

@app.get("/api/v1/health")
async def health_check():
    return {"status": "online", "service": "Trading LLM API"}
