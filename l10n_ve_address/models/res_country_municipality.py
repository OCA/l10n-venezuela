from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ResCountryMunicipality(models.Model):
    _name = "res.country.municipality"
    _description = "Municipality"

    code = fields.Char(required=True)
    country_id = fields.Many2one("res.country", string="Country", required=True)
    state_id = fields.Many2one(
        "res.country.state",
        string="State",
        required=True,
        ondelete="restrict",
    )
    name = fields.Char(string="Municipality", required=True)
    l10n_ve_cne_code = fields.Char(
        string="CNE Code",
        size=2,
        copy=False,
        help="Code assigned by the National Electoral Council (CNE).",
    )
    active = fields.Boolean(default=True)

    _state_code_uniq = models.Constraint(
        "unique(state_id, code)",
        "The municipality code must be unique per state.",
    )
    _state_name_uniq = models.Constraint(
        "unique(state_id, name)",
        "The municipality name must be unique per state.",
    )

    @api.onchange("name")
    def on_change_state(self):
        self.name = str(self.name or "").upper().strip()

    @api.constrains("country_id", "state_id")
    def _check_state_country(self):
        for record in self:
            if record.state_id.country_id != record.country_id:
                raise ValidationError(
                    self.env._("The state must belong to the selected country.")
                )
