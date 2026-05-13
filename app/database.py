from fastapi import FastAPI
from app.database import db

app = FastAPI(
    title="E-Reputation API",
    description="API pour centraliser et analyser les avis Google Business",
    version="1.0.0"
)

@app.get("/")
def root():
    return {"message": "E-Reputation API is running !"}

@app.get("/health")
async def health():
    try:
        await db.command("ping")
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        return {"status": "error", "database": str(e)}