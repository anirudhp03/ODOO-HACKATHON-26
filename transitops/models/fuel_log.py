from odoo import fields, models


class TransitFuelLog(models.Model):
    _name = 'transitops.fuel.log'
    _description = 'Fuel Log'
    _order = 'date desc'

    vehicle_id = fields.Many2one('transitops.vehicle', string='Vehicle', required=True)
    liters = fields.Float(string='Liters', required=True)
    cost = fields.Float(string='Cost', required=True)
    date = fields.Date(string='Date', default=fields.Date.context_today, required=True)
