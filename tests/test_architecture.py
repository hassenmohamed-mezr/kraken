"""NFR-MNT-01: Odoo details stay inside the adapter and the Odoo module."""

import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
ODOO_MODEL = re.compile(r"\b(sale\.order|purchase\.order|stock\.(quant|picking)|res\.partner)\b")


def python_files(folder: str) -> list[Path]:
    return list((ROOT / folder).rglob("*.py"))


def test_services_do_not_use_odoo_model_names():
    offenders = [str(f) for f in python_files("apps") if ODOO_MODEL.search(f.read_text("utf-8"))]
    assert offenders == []


def test_head_never_imports_an_adapter():
    offenders = [
        str(f) for f in python_files("apps/head") if "kraken_adapters" in f.read_text("utf-8")
    ]
    assert offenders == []
