from odoo import api, fields, models
from odoo.exceptions import ValidationError
from datetime import date


class TransitDriver(models.Model):
    _name = 'transitops.driver'
    _description = 'Driver'

    name = fields.Char(string='Name', required=True)
    license_number = fields.Char(string='License Number', required=True, copy=False)
    license_category = fields.Char(string='License Category')
    license_expiry_date = fields.Date(string='License Expiry Date', required=True)
    contact_number = fields.Char(string='Contact Number')
    safety_score = fields.Float(string='Safety Score', default=100.0)
    status = fields.Selection([
        ('available', 'Available'),
        ('on_trip', 'On Trip'),
        ('off_duty', 'Off Duty'),
        ('suspended', 'Suspended'),
    ], string='Status', default='available', required=True, tracking=True)

    trip_ids = fields.One2many('transitops.trip', 'driver_id', string='Trips')
    license_valid = fields.Boolean(compute='_compute_license_valid', store=True)

    _sql_constraints = [
        ('license_number_unique', 'unique(license_number)', 'License number must be unique!'),
    ]

    @api.depends('license_expiry_date')
    def _compute_license_valid(self):
        today = date.today()
        for driver in self:
            driver.license_valid = bool(driver.license_expiry_date and driver.license_expiry_date >= today)

    @api.constrains('license_expiry_date', 'status')
    def _check_assignment_eligibility(self):
        # Safety net; actual blocking happens at trip dispatch time too
        pass
