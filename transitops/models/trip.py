from odoo import api, fields, models
from odoo.exceptions import ValidationError, UserError
from datetime import date


class TransitTrip(models.Model):
    _name = 'transitops.trip'
    _description = 'Trip'
    _rec_name = 'name'
    _order = 'id desc'

    name = fields.Char(string='Trip Reference', copy=False, readonly=True, default='New')
    source = fields.Char(string='Source', required=True)
    destination = fields.Char(string='Destination', required=True)
    vehicle_id = fields.Many2one('transitops.vehicle', string='Vehicle', required=True,
                                  domain="[('status', '=', 'available')]")
    driver_id = fields.Many2one('transitops.driver', string='Driver', required=True,
                                 domain="[('status', '=', 'available')]")
    cargo_weight = fields.Float(string='Cargo Weight (kg)', required=True)
    planned_distance = fields.Float(string='Planned Distance (km)')
    actual_distance = fields.Float(string='Actual Distance (km)')
    fuel_consumed = fields.Float(string='Fuel Consumed (liters)')
    final_odometer = fields.Float(string='Final Odometer')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('dispatched', 'Dispatched'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True, tracking=True)

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('transitops.trip') or 'New'
        return super().create(vals)

    @api.constrains('cargo_weight', 'vehicle_id')
    def _check_cargo_weight(self):
        for trip in self:
            if trip.vehicle_id and trip.cargo_weight > trip.vehicle_id.max_load_capacity:
                raise ValidationError(
                    f"Cargo weight ({trip.cargo_weight} kg) exceeds vehicle's max load "
                    f"capacity ({trip.vehicle_id.max_load_capacity} kg)."
                )

    def action_dispatch(self):
        for trip in self:
            if trip.state != 'draft':
                raise UserError('Only draft trips can be dispatched.')
            vehicle = trip.vehicle_id
            driver = trip.driver_id

            if vehicle.status not in ('available',):
                raise UserError(f'Vehicle {vehicle.registration_number} is not available for dispatch.')
            if driver.status != 'available':
                raise UserError(f'Driver {driver.name} is not available for dispatch.')
            if not driver.license_valid:
                raise UserError(f'Driver {driver.name} has an expired license and cannot be assigned.')
            if driver.status == 'suspended':
                raise UserError(f'Driver {driver.name} is suspended and cannot be assigned.')
            if trip.cargo_weight > vehicle.max_load_capacity:
                raise UserError('Cargo weight exceeds vehicle capacity.')

            vehicle.status = 'on_trip'
            driver.status = 'on_trip'
            trip.state = 'dispatched'

    def action_complete(self):
        for trip in self:
            if trip.state != 'dispatched':
                raise UserError('Only dispatched trips can be completed.')
            trip.state = 'completed'
            if trip.final_odometer:
                trip.actual_distance = trip.final_odometer - trip.vehicle_id.odometer
                trip.vehicle_id.odometer = trip.final_odometer
            elif not trip.actual_distance:
                trip.actual_distance = trip.planned_distance

            # Restore to available unless vehicle/driver were separately moved (e.g. retired)
            if trip.vehicle_id.status == 'on_trip':
                trip.vehicle_id.status = 'available'
            if trip.driver_id.status == 'on_trip':
                trip.driver_id.status = 'available'

    def action_cancel(self):
        for trip in self:
            if trip.state == 'dispatched':
                if trip.vehicle_id.status == 'on_trip':
                    trip.vehicle_id.status = 'available'
                if trip.driver_id.status == 'on_trip':
                    trip.driver_id.status = 'available'
            trip.state = 'cancelled'

    def action_reset_draft(self):
        for trip in self:
            trip.state = 'draft'
