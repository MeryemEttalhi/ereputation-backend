from fastapi import FastAPI
from app.api.v1.endpoints.RegisterRoutes import router as register_router
from app.api.v1.endpoints.LoginRoutes import router as login_router
from app.api.v1.endpoints.PasswordRoutes import router as password_router

app = FastAPI(
    title="E-Reputation API",
    description="API pour centraliser et analyser les avis Google Business",
    version="1.0.0"
)

app.include_router(register_router, prefix="/api/v1")
app.include_router(login_router, prefix="/api/v1")
app.include_router(password_router, prefix="/api/v1")

@app.get("/")
def root():
    return {"message": "E-Reputation API is running !"}

@app.get("/health")
def health():
    return {"status": "ok"}