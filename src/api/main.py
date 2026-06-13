from fastapi import FastAPI
from src.core.config import settings
from src.api.endpoints.sos_challenge import router as sos_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

app.include_router(sos_router)

@app.get("/health")
def health_check():
    return {"status": "healthy", "project": settings.PROJECT_NAME}

@app.get("/")
def read_root():
    return {"message": "Welcome to FreshHabits API. Visit /docs for Swagger documentation."}
