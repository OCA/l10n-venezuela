from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ResCountryMunicipality(models.Model):
    _name = "res.country.municipality"
    _description = "Municipality"

    code = fields.Char(required=True)
    country_id = fields.Many2one("res.country", string="Country", required=True)
    state_id = fields.Many2many("res.country.state", string="State", required=True)
    name = fields.Char(string="Municipality", required=True)
    l10n_ve_cne_code = fields.Char(
        string="CNE Code",
        size=2,
        copy=False,
        help="Code assigned by the National Electoral Council (CNE).",
    )
    l10n_ve_ine_code = fields.Char(
        string="INE Code",
        size=2,
        copy=False,
        help="Code assigned by the National Statistics Institute (INE).",
    )
    active = fields.Boolean(default=True)

    @api.onchange("name")
    def on_change_state(self):
        self.name = str(self.name or "").upper().strip()

    @api.constrains("country_id", "state_id", "name")
    def constraint_unique_municipality(self):
        for record in self:
            municipality = self.search(
                [
                    ("country_id", "=", record.country_id.id),
                    ("state_id", "=", record.state_id.id),
                    ("name", "=", record.name),
                    ("id", "!=", record.id),
                ]
            )

            if any(municipality):
                raise ValidationError(
                    self.env._("The municipality is already registered")
                )
