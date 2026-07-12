from odoo import api, fields, models


class TransitMaintenance(models.Model):
    _name = 'transitops.maintenance'
    _description = 'Maintenance Log'
    _order = 'date desc'

    vehicle_id = fields.Many2one('transitops.vehicle', string='Vehicle', required=True)
    description = fields.Char(string='Description', required=True)
    cost = fields.Float(string='Cost')
    date = fields.Date(string='Date', default=fields.Date.context_today)
    state = fields.Selection([
        ('active', 'Active'),
        ('closed', 'Closed'),
    ], string='Status', default='active', required=True)

    @api.model
    def create(self, vals):
        record = super().create(vals)
        if record.state == 'active' and record.vehicle_id.status != 'retired':
            record.vehicle_id.status = 'in_shop'
        return record

    def action_close(self):
        for rec in self:
            rec.state = 'closed'
            if rec.vehicle_id.status != 'retired':
                # Only restore if no other active maintenance logs remain
                other_active = self.search([
                    ('vehicle_id', '=', rec.vehicle_id.id),
                    ('state', '=', 'active'),
                    ('id', '!=', rec.id),
                ])
                if not other_active:
                    rec.vehicle_id.status = 'available'

    def action_reopen(self):
        for rec in self:
            rec.state = 'active'
            if rec.vehicle_id.status != 'retired':
                rec.vehicle_id.status = 'in_shop'
