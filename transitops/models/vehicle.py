from odoo import api, fields, models
from odoo.exceptions import ValidationError


class TransitVehicle(models.Model):
    _name = 'transitops.vehicle'
    _description = 'Vehicle'
    _rec_name = 'registration_number'

    registration_number = fields.Char(string='Registration Number', required=True, copy=False)
    name = fields.Char(string='Vehicle Name/Model', required=True)
    vehicle_type = fields.Selection([
        ('truck', 'Truck'),
        ('van', 'Van'),
        ('car', 'Car'),
        ('bike', 'Bike'),
    ], string='Type', required=True, default='van')
    max_load_capacity = fields.Float(string='Max Load Capacity (kg)', required=True)
    odometer = fields.Float(string='Odometer (km)', default=0.0)
    acquisition_cost = fields.Float(string='Acquisition Cost')
    region = fields.Char(string='Region')
    status = fields.Selection([
        ('available', 'Available'),
        ('on_trip', 'On Trip'),
        ('in_shop', 'In Shop'),
        ('retired', 'Retired'),
    ], string='Status', default='available', required=True, tracking=True)

    trip_ids = fields.One2many('transitops.trip', 'vehicle_id', string='Trips')
    maintenance_ids = fields.One2many('transitops.maintenance', 'vehicle_id', string='Maintenance Logs')
    fuel_log_ids = fields.One2many('transitops.fuel.log', 'vehicle_id', string='Fuel Logs')
    expense_ids = fields.One2many('transitops.expense', 'vehicle_id', string='Expenses')

    total_fuel_cost = fields.Float(compute='_compute_costs', store=True)
    total_maintenance_cost = fields.Float(compute='_compute_costs', store=True)
    total_operational_cost = fields.Float(compute='_compute_costs', store=True)
    total_distance = fields.Float(compute='_compute_costs', store=True)
    fuel_efficiency = fields.Float(compute='_compute_costs', store=True, help='Distance / Fuel (km per liter)')
    total_revenue = fields.Float(string='Revenue', default=0.0, help='Manually entered or linked to billing')
    roi = fields.Float(compute='_compute_costs', store=True, string='ROI')

    _sql_constraints = [
        ('registration_number_unique', 'unique(registration_number)',
         'Vehicle registration number must be unique!'),
    ]

    @api.depends('fuel_log_ids.cost', 'fuel_log_ids.liters', 'maintenance_ids.cost',
                 'maintenance_ids.state', 'trip_ids.actual_distance', 'trip_ids.state',
                 'total_revenue', 'acquisition_cost')
    def _compute_costs(self):
        for vehicle in self:
            fuel_cost = sum(vehicle.fuel_log_ids.mapped('cost'))
            fuel_liters = sum(vehicle.fuel_log_ids.mapped('liters'))
            maint_cost = sum(vehicle.maintenance_ids.mapped('cost'))
            distance = sum(vehicle.trip_ids.filtered(lambda t: t.state == 'completed').mapped('actual_distance'))

            vehicle.total_fuel_cost = fuel_cost
            vehicle.total_maintenance_cost = maint_cost
            vehicle.total_operational_cost = fuel_cost + maint_cost
            vehicle.total_distance = distance
            vehicle.fuel_efficiency = (distance / fuel_liters) if fuel_liters else 0.0
            vehicle.roi = ((vehicle.total_revenue - vehicle.total_operational_cost) / vehicle.acquisition_cost) \
                if vehicle.acquisition_cost else 0.0

    @api.constrains('max_load_capacity')
    def _check_capacity(self):
        for vehicle in self:
            if vehicle.max_load_capacity <= 0:
                raise ValidationError('Maximum load capacity must be greater than zero.')

    def name_get(self):
        result = []
        for rec in self:
            result.append((rec.id, f'{rec.registration_number} - {rec.name}'))
        return result
