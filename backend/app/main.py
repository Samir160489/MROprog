from fastapi import FastAPI

app = FastAPI(
    title="MROprog API",
    description="Backend API for aviation maintenance processes.",
    version="0.1.0",
)

@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}
