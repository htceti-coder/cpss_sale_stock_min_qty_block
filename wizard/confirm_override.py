from odoo import models, fields


class ConfirmOverride(models.TransientModel):
    _name = 'cpss.confirm.override'
    _description = 'Confirmation Override'

    message = fields.Text(readonly=True)
    order_id = fields.Many2one('sale.order')

    def action_confirm(self):
        import logging
        _logger = logging.getLogger(__name__)

        _logger.warning("ORDER NAME: %s", self.order_id.name)
        _logger.warning("CLIENT REF: %s", self.order_id.client_order_ref)

        return self.order_id.with_context(
            cpss_force_confirm=self.order_id.id
        ).action_confirm()

    def action_cancel(self):
        return {'type': 'ir.actions.act_window_close'}