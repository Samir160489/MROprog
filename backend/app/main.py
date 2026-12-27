from fastapi import FastAPI

from .auth_routes import router as auth_router

app = FastAPI(
    title="MROprog API",
    description="Backend API for aviation maintenance processes.",
    version="0.1.0",
)

app.include_router(auth_router)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}
