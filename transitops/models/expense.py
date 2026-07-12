from odoo import fields, models


class TransitExpense(models.Model):
    _name = 'transitops.expense'
    _description = 'Expense'
    _order = 'date desc'

    vehicle_id = fields.Many2one('transitops.vehicle', string='Vehicle', required=True)
    expense_type = fields.Selection([
        ('toll', 'Toll'),
        ('maintenance', 'Maintenance'),
        ('other', 'Other'),
    ], string='Type', default='toll', required=True)
    amount = fields.Float(string='Amount', required=True)
    date = fields.Date(string='Date', default=fields.Date.context_today, required=True)
    notes = fields.Char(string='Notes')
