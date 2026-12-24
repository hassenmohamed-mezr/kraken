from fastapi import FastAPI

app = FastAPI(title="Kraken Tools")


@app.get("/health")
def health() -> dict[str, str]:
    return {"service": "tools", "status": "ok"}
