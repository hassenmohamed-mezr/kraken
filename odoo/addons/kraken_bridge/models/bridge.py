from odoo import api, models

# The Odoo groups that decide a user's level in Kraken (SRS, Appendix B).
KRAKEN_GROUPS = [
    "base.group_system",
    "sales_team.group_sale_manager",
    "sales_team.group_sale_salesman",
    "purchase.group_purchase_manager",
    "purchase.group_purchase_user",
    "stock.group_stock_manager",
    "stock.group_stock_user",
]


class KrakenBridge(models.AbstractModel):
    _name = "kraken.bridge"
    _description = "Kraken Bridge"

    @api.model
    def whoami(self):
        """Return the calling user and the groups that matter to Kraken."""
        user = self.env.user
        return {
            "id": user.id,
            "name": user.name,
            "login": user.login,
            "groups": [group for group in KRAKEN_GROUPS if user.has_group(group)],
        }

    # Phase 2 (Team B): snapshot, execute and result_of. See SDS sections 5.4 and 6.4.
