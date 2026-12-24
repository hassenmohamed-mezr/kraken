import os

import httpx
from fastapi import FastAPI

ODOO_URL = os.environ.get("ODOO_URL", "http://odoo:8069")

app = FastAPI(title="Kraken Tools")


@app.get("/health")
def health() -> dict[str, str]:
    return {"service": "tools", "status": "ok"}


@app.get("/status")
def status() -> dict[str, bool]:
    """Whether this service is up and can reach Odoo over the private network."""
    try:
        odoo = httpx.get(f"{ODOO_URL}/web/health", timeout=3).status_code == 200
    except httpx.HTTPError:
        odoo = False
    return {"tools": True, "odoo": odoo}
