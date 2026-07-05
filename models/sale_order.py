from odoo import models, _
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def action_confirm(self):
        for order in self:
            for line in order.order_line:
                product = line.product_id

                if not product or product.type != 'product':
                    continue

                # Get available quantity (on-hand)
                qty_available = product.virtual_available

                # Get minimum quantity (reordering rule)
                warehouse = order.warehouse_id

                orderpoint = self.env['stock.warehouse.orderpoint'].search([
                    ('product_id', '=', product.id),
                    ('warehouse_id', '=', warehouse.id)
                ], limit=1)

                min_qty = orderpoint.product_min_qty if orderpoint else 0.0

                # Compute remaining quantity after sale
                remaining_qty = qty_available - line.product_uom_qty

                if remaining_qty < min_qty:
                    raise UserError(_(
                        "You cannot confirm this sale order.\n\n"
                        "Product: %s\n"
                        "Available: %.2f\n"
                        "Minimum Required: %.2f\n"
                        "After Sale: %.2f\n\n"
                        "This sale would drop stock below the safety level."
                    ) % (
                        product.display_name,
                        qty_available,
                        min_qty,
                        remaining_qty
                    ))

        return super().action_confirm()