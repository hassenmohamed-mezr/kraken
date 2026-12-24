"""A stand-in for the agent, so the chat works before the agent exists.

It answers a few fixed requests from invented data. The replies have the same shape
the real agent will use (SDS 6.1), so the web chat will not change when this file is
replaced. Nothing here is connected to Odoo.
"""

import re
import time
from uuid import uuid4

from kraken_contracts.permissions import permitted_tools

PREVIEW_SECONDS = 300

GROUP_BY_ROLE = {
    "owner": "base.group_system",
    "sales_user": "sales_team.group_sale_salesman",
    "purchase_user": "purchase.group_purchase_user",
    "stock_user": "stock.group_stock_user",
}

STOCK = {"كرسي مكتب": 10, "ترابيزة اجتماعات": 4, "لمبة مكتب": 0}
PRICES = {"كرسي مكتب": 1500, "ترابيزة اجتماعات": 6200, "لمبة مكتب": 350}
PRODUCT_WORDS = {
    "كرسي": "كرسي مكتب",
    "كراسي": "كرسي مكتب",
    "ترابيز": "ترابيزة اجتماعات",
    "لمب": "لمبة مكتب",
}
CUSTOMERS = {"c1": "محمد أحمد", "c2": "محمد سيد"}
NUMBER_WORDS = {
    "واحد": 1,
    "اتنين": 2,
    "تلات": 3,
    "اربع": 4,
    "خمس": 5,
    "ست": 6,
    "سبع": 7,
    "تمن": 8,
    "تسع": 9,
    "عشر": 10,
}

# One process and one user at a time are enough for a demo.
_waiting: dict[str, dict] = {}
_operations: dict[str, dict] = {}


def _text(message: str, tool: str | None = None) -> dict:
    return {"kind": "text", "text": message, "tool": tool}


def _normalize(text: str) -> str:
    text = text.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩أإآ", "0123456789ااا"))
    return re.sub(r"\s+", " ", text).strip().lower()


def _product(text: str) -> str | None:
    return next((name for word, name in PRODUCT_WORDS.items() if word in text), None)


def _quantity(text: str) -> int | None:
    if digits := re.search(r"\d+", text):
        return int(digits.group())
    for word in text.split():
        for number, value in NUMBER_WORDS.items():
            if word.startswith(number):
                return value
    return None


def _preview(customer: str, product: str, quantity: int, note: str | None = None) -> dict:
    operation_id = str(uuid4())
    _operations[operation_id] = {
        "customer": customer,
        "product": product,
        "quantity": quantity,
        "expires": time.monotonic() + PREVIEW_SECONDS,
        "result": None,
    }
    available = STOCK[product]
    warnings = [note] if note else []
    if available < quantity:
        warnings.append(f"المتاح في المخزن {available} بس، والمطلوب {quantity}.")
    return {
        "kind": "preview",
        "text": "راجع الطلب قبل ما أنفذه:",
        "tool": "create_quotation",
        "preview": {
            "operation_id": operation_id,
            "title": "عرض سعر جديد",
            "lines": [
                ["العميل", customer],
                ["المنتج", product],
                ["الكمية", str(quantity)],
                ["الإجمالي", f"{PRICES[product] * quantity:,} جنيه"],
            ],
            "warnings": warnings,
        },
    }


def reply(text: str, role: str, choice: dict | None = None) -> dict:
    tools = permitted_tools({GROUP_BY_ROLE[role]})
    refusal = _text("مش هقدر أساعدك في الطلب ده من حسابك. ممكن تكلم مديرك.")

    if choice:
        request = _waiting.pop(choice["request_id"], None)
        if request is None or choice["option_id"] not in CUSTOMERS:
            return _text("السؤال ده خلص وقته. اكتب الطلب تاني.")
        if "create_quotation" not in tools:
            return refusal
        return _preview(CUSTOMERS[choice["option_id"]], request["product"], request["quantity"])

    said = _normalize(text)
    product, quantity = _product(said), _quantity(said)

    if any(word in said for word in ("طلب", "عرض سعر", "فاتوره", "فاتورة")):
        if "create_quotation" not in tools:
            return refusal
        if product is None:
            return _text("عايز أنهي منتج؟ عندي كرسي مكتب، وترابيزة اجتماعات، ولمبة مكتب.")
        if not quantity:
            return _text(f"كام قطعة من {product}؟ اكتب الطلب تاني ومعاه العدد.")
        request_id = str(uuid4())
        _waiting[request_id] = {"product": product, "quantity": quantity}
        return {
            "kind": "question",
            "text": "فيه عميلين اسمهم محمد. تقصد مين؟",
            "tool": "find_customer",
            "request_id": request_id,
            "options": [{"id": key, "label": name} for key, name in CUSTOMERS.items()],
        }

    if any(word in said for word in ("بعنا", "مبيعات", "بعت")):
        if "get_sales_summary" not in tools:
            return refusal
        return _text("مبيعات الأسبوع اللي فات: 23 قطعة بإجمالي 48,600 جنيه.", "get_sales_summary")

    if product and "get_stock_level" in tools:
        available = STOCK[product]
        answer = f"فاضل {available} من {product}." if available else f"{product} خلصان من المخزن."
        return _text(answer, "get_stock_level")

    return _text("لسه بتعلم. جرب تسألني عن المخزون أو المبيعات، أو اطلب عرض سعر.")


def confirm(operation_id: str) -> dict:
    operation = _operations.get(operation_id)
    if operation is None:
        return _text("العملية دي مش موجودة أو اتلغت.")
    if operation["result"]:
        return operation["result"]  # a double click has no second effect
    if time.monotonic() > operation["expires"]:
        del _operations[operation_id]
        return _preview(
            operation["customer"], operation["product"], operation["quantity"], "دي مراجعة جديدة."
        )
    number = 1000 + sum(1 for item in _operations.values() if item["result"]) + 1
    operation["result"] = _text(
        f"تم. عرض السعر رقم S{number} اتعمل باسم {operation['customer']}.", "create_quotation"
    )
    return operation["result"]


def cancel(operation_id: str) -> dict:
    operation = _operations.get(operation_id)
    if operation and operation["result"]:
        return _text("العملية اتنفذت بالفعل، فمينفعش تتلغي من هنا.")
    _operations.pop(operation_id, None)
    return _text("اتلغى. مفيش أي حاجة اتسجلت.")
