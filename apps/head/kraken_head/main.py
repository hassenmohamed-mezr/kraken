import os
from typing import Literal

import httpx
from fastapi import FastAPI
from pydantic import BaseModel, Field

from kraken_head import demo

TOOLS_URL = os.environ.get("TOOLS_URL", "http://tools:8100")

app = FastAPI(title="Kraken Head")


class Choice(BaseModel):
    request_id: str
    option_id: str


class Message(BaseModel):
    text: str = Field(max_length=2000)
    # Demo only. The real role will come from the session, never from the browser.
    role: Literal["owner", "sales_user", "purchase_user", "stock_user"] = "owner"
    choice: Choice | None = None


@app.get("/health")
def health() -> dict[str, str]:
    return {"service": "head", "status": "ok"}


@app.get("/api/pieces")
def pieces() -> dict[str, bool]:
    """Which parts of Kraken work right now. Set a part to a real check when it is built."""
    try:
        status = httpx.get(f"{TOOLS_URL}/status", timeout=4).json()
    except (httpx.HTTPError, ValueError):
        status = {}
    return {
        "head": True,
        "tools": status.get("tools") is True,
        "odoo": status.get("odoo") is True,
        "adapter": False,
        "agent": False,
    }


@app.post("/api/messages")
def send_message(message: Message) -> dict:
    choice = message.choice.model_dump() if message.choice else None
    return demo.reply(message.text, message.role, choice)


@app.post("/api/operations/{operation_id}/confirm")
def confirm_operation(operation_id: str) -> dict:
    return demo.confirm(operation_id)


@app.post("/api/operations/{operation_id}/cancel")
def cancel_operation(operation_id: str) -> dict:
    return demo.cancel(operation_id)
