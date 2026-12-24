"""TC-SES-03: each account sees exactly the tools in SRS Appendix C."""

import pytest

from kraken_contracts.permissions import TOOL_ROLES, WRITE_TOOLS, permitted_tools


def test_catalogue_has_nine_read_and_seven_write_tools():
    assert len(TOOL_ROLES) == 16
    assert len(WRITE_TOOLS) == 7
    assert set(TOOL_ROLES) >= WRITE_TOOLS


@pytest.mark.parametrize(
    ("group", "count"),
    [
        ("base.group_system", 16),
        ("sales_team.group_sale_manager", 8),
        ("sales_team.group_sale_salesman", 7),
        ("purchase.group_purchase_manager", 8),
        ("purchase.group_purchase_user", 7),
        ("stock.group_stock_manager", 6),
        ("stock.group_stock_user", 5),
    ],
)
def test_number_of_tools_per_level(group, count):
    assert len(permitted_tools({group})) == count


def test_sales_user_never_sees_other_departments_or_manager_tools():
    tools = permitted_tools({"sales_team.group_sale_salesman"})
    assert not tools & {"get_purchase_summary", "cancel_sales_order", "adjust_stock"}


def test_two_departments_are_combined():
    tools = permitted_tools({"sales_team.group_sale_salesman", "stock.group_stock_user"})
    assert {"create_quotation", "validate_receipt"} <= tools


def test_unknown_or_missing_groups_get_nothing():
    assert permitted_tools(set()) == set()
    assert permitted_tools({"base.group_user"}) == set()
