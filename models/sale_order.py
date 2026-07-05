from odoo.exceptions import UserError
from odoo import _, models

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def action_confirm(self):

        # ✅ BYPASS when coming from wizard
        if self.env.context.get('cpss_force_confirm') in self.ids:
            return super().action_confirm()

        config = self.env['ir.config_parameter'].sudo()
        mode = config.get_param('cpss.stock_mode', 'block')
        allow_override = config.get_param('cpss.allow_manager_override', 'False') == 'True'

        user = self.env.user

        for order in self:
            for line in order.order_line:
                product = line.product_id

                if product.virtual_available < product.cpss_block_below_min:

                    # WARNING
                    if mode == 'warning':
                        return {
                            'type': 'ir.actions.client',
                            'tag': 'display_notification',
                            'params': {
                                'title': _('Avertissement'),
                                'message': _("Stock sous le minimum autorisé."),
                                'type': 'warning',
                                'sticky': False,
                            }
                        }

                    # BLOCK
                    if mode == 'block':

                        if allow_override and user.has_group(
                                'cpss_sale_stock_min_qty_block.group_allow_below_min_stock'):
                            return {
                                'type': 'ir.actions.act_window',
                                'name': 'Override',
                                'res_model': 'cpss.confirm.override',
                                'view_mode': 'form',
                                'target': 'new',
                                'context': {
                                    'default_order_id': order.id,
                                    'default_message': _("Stock sous le minimum autorisé.")
                                }
                            }

                        raise UserError(_(
                            "Stock insuffisant : vous ne pouvez pas confirmer cette vente."
                        ))

        return super().action_confirm()