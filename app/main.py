from fastapi import FastAPI

app = FastAPI(
    title="E-Reputation API",
    description="API pour centraliser et analyser les avis Google Business",
    version="1.0.0"
)

@app.get("/")
def root():
    return {"message": "E-Reputation API is running !"}

@app.get("/health")
def health():
    return {"status": "ok"}