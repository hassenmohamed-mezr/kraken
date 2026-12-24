"""Which tools each user may use (SRS, Appendices B and C)."""

from enum import StrEnum


class Role(StrEnum):
    OWNER = "owner"
    SALES_MANAGER = "sales_manager"
    SALES_USER = "sales_user"
    PURCHASE_MANAGER = "purchase_manager"
    PURCHASE_USER = "purchase_user"
    STOCK_MANAGER = "stock_manager"
    STOCK_USER = "stock_user"


ROLE_BY_ODOO_GROUP = {
    "base.group_system": Role.OWNER,
    "sales_team.group_sale_manager": Role.SALES_MANAGER,
    "sales_team.group_sale_salesman": Role.SALES_USER,
    "purchase.group_purchase_manager": Role.PURCHASE_MANAGER,
    "purchase.group_purchase_user": Role.PURCHASE_USER,
    "stock.group_stock_manager": Role.STOCK_MANAGER,
    "stock.group_stock_user": Role.STOCK_USER,
}

# A manager can do everything a user of the same department can.
_INCLUDES = {
    Role.SALES_MANAGER: Role.SALES_USER,
    Role.PURCHASE_MANAGER: Role.PURCHASE_USER,
    Role.STOCK_MANAGER: Role.STOCK_USER,
}

_ALL_USERS = {Role.SALES_USER, Role.PURCHASE_USER, Role.STOCK_USER}

TOOL_ROLES: dict[str, set[Role]] = {
    # Read tools
    "find_product": _ALL_USERS,
    "get_stock_level": _ALL_USERS,
    "list_low_stock": {Role.PURCHASE_USER, Role.STOCK_USER},
    "find_customer": {Role.SALES_USER},
    "get_sales_summary": {Role.SALES_USER},
    "get_order_status": {Role.SALES_USER},
    "find_supplier": {Role.PURCHASE_USER},
    "list_purchase_orders": {Role.PURCHASE_USER, Role.STOCK_USER},
    "get_purchase_summary": {Role.PURCHASE_USER},
    # Write tools
    "create_quotation": {Role.SALES_USER},
    "confirm_sales_order": {Role.SALES_USER},
    "cancel_sales_order": {Role.SALES_MANAGER},
    "create_rfq": {Role.PURCHASE_USER},
    "confirm_purchase_order": {Role.PURCHASE_MANAGER},
    "validate_receipt": {Role.STOCK_USER},
    "adjust_stock": {Role.STOCK_MANAGER},
}

WRITE_TOOLS = frozenset(
    {
        "create_quotation",
        "confirm_sales_order",
        "cancel_sales_order",
        "create_rfq",
        "confirm_purchase_order",
        "validate_receipt",
        "adjust_stock",
    }
)


def roles_for(odoo_groups: set[str]) -> set[Role]:
    roles = {ROLE_BY_ODOO_GROUP[g] for g in odoo_groups if g in ROLE_BY_ODOO_GROUP}
    return roles | {_INCLUDES[r] for r in roles if r in _INCLUDES}


def permitted_tools(odoo_groups: set[str]) -> set[str]:
    """The blind-man principle: a tool missing from this set does not exist for the user."""
    roles = roles_for(odoo_groups)
    if Role.OWNER in roles:
        return set(TOOL_ROLES)
    return {tool for tool, allowed in TOOL_ROLES.items() if allowed & roles}
