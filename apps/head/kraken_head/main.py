from fastapi import FastAPI

app = FastAPI(title="Kraken Head")


@app.get("/health")
def health() -> dict[str, str]:
    return {"service": "head", "status": "ok"}
